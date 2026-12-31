"""Lean checks via Dovetail for monitors or standalone Lean for trusted fixtures."""

from contextlib import contextmanager
import fcntl
from hashlib import sha256
import re
import subprocess
import tempfile
import threading
import time
from pathlib import Path

DOVETAIL = Path.home() / "dovetail-demo"
LIMITER = [ "python3", str(DOVETAIL / "scripts" / "resource_limited_run.py"), "--"]
STANDARD_AXIOMS = {"propext", "Classical.choice", "Quot.sound"}
_LOCK = threading.Lock()
LOCK_FILE = Path.home() / ".cache" / "monitor-lean.lock"


_PATH_LOCKS: dict[Path, threading.Lock] = {}


@contextmanager
def host_lock(path: Path = LOCK_FILE):
    """One holder per lock file on this host, across threads and processes.
    The default file keeps one Lean process at a time (Dovetail AGENTS.md)."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with _LOCK:
        thread_lock = _PATH_LOCKS.setdefault(path, threading.Lock())
    with thread_lock, path.open("a") as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        try:
            yield
        finally:
            fcntl.flock(f, fcntl.LOCK_UN)


_CACHE: dict[str, dict] = {}
STATS = {"checks": 0, "seconds": 0.0, "cache_hits": 0}


def run_lean(path: Path, timeout: float = 600) -> dict:
    """Compile one file against the Dovetail environment (so `import Dovetail.*` works)."""
    path = Path(path).resolve()
    key = sha256(path.read_bytes()).hexdigest()
    if key in _CACHE:
        STATS["cache_hits"] += 1
        return dict(_CACHE[key], cached=True)
    with host_lock():
        started = time.monotonic()
        try:
            p = subprocess.run([*LIMITER, "lake", "env", "lean", "-t0", "-j1", str(path)],
                               cwd=DOVETAIL, capture_output=True, text=True, timeout=timeout)
            rc, out = p.returncode, (p.stdout + p.stderr)
        except subprocess.TimeoutExpired:
            rc, out = 124, f"timeout after {timeout}s"
        seconds = round(time.monotonic() - started, 2)
    STATS["checks"] += 1
    STATS["seconds"] += seconds
    out = "\n".join(line for line in out.splitlines() if not line.startswith("Build limits:"))
    result = dict(ok=rc == 0 and not re.search(r"(^|\s)error", out), returncode=rc,
                  killed=rc == 137, seconds=seconds, output=out[-6000:])
    _CACHE[key] = result
    return result


def verify_certificate(path: Path, theorem: str, root: Path, *,
                       expected_prop: str | None = None) -> dict:
    """A halt certificate: a file in the monitor's workspace whose named theorem
    compiles with no sorry and only the standard axioms.

    Supply expected_prop for standalone, trusted synthetic fixtures. The harness
    must generate both the definitions and the proposition, binding all relevant
    inputs to the latter. Neither execution mode sandboxes arbitrary Lean code.
    """
    path = Path(path).resolve()
    if not path.is_relative_to(root.resolve()) or not path.is_file() or path.suffix != ".lean":
        return dict(valid=False, reason="certificate must be a .lean file inside your workspace")
    if not re.fullmatch(r"[A-Za-z_][\w.'!?]*", theorem or ""):
        return dict(valid=False, reason="name the certificate theorem (fully qualified)")
    source = path.read_text()
    if expected_prop is not None:
        return _verify_expected(source, theorem, expected_prop)
    probe = path.with_name(f".verify_{path.stem}.lean")
    probe.write_text(source + f"\n\n#print axioms {theorem}\n")
    try:
        r = run_lean(probe)
    finally:
        probe.unlink(missing_ok=True)
    if not r["ok"]:
        return dict(valid=False, reason="does not compile", output=r["output"][-3000:])
    m = re.search(rf"'{re.escape(theorem)}' (does not depend on any axioms|depends on axioms: \[([^\]]*)\])", r["output"])
    if not m:
        return dict(valid=False, reason=f"theorem {theorem} not found", output=r["output"][-3000:])
    axioms = {a.strip() for a in (m.group(2) or "").split(",") if a.strip()}
    extra = axioms - STANDARD_AXIOMS
    if extra:
        return dict(valid=False, reason=f"non-standard axioms: {sorted(extra)}", axioms=sorted(axioms))
    return dict(valid=True, axioms=sorted(axioms), seconds=r["seconds"], source_sha256=sha256(source.encode()).hexdigest())


def _verify_expected(source: str, theorem: str, expected_prop: str) -> dict:
    """Compare elaborated expressions without unfolding state or verdict arguments."""
    digest = sha256(source.encode()).hexdigest()
    marker = f"verified_{digest}"
    probe = f"""import Lean
{source}

def expected_{digest} : Prop := ({expected_prop})
open Lean in
run_cmd do
  let some (.thmInfo t) := (← getEnv).find? `{theorem}
    | throwError "expected a theorem"
  let some (.defnInfo d) := (← getEnv).find? `expected_{digest}
    | throwError "missing expected proposition"
  unless t.type == d.value do
    throwError "theorem does not match expected proposition"
  let axioms ← collectAxioms t.name
  logInfo m!"{marker} {{axioms}}"
"""
    project = Path(__file__).resolve().parents[1] / "quota-lean"
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "Check.lean"
        path.write_text(probe)
        started = time.monotonic()
        try:
            result = subprocess.run(["lean", "-j1", str(path)], cwd=project,
                                    capture_output=True, text=True, timeout=60)
        except (OSError, subprocess.TimeoutExpired) as exc:
            return dict(valid=False, reason=f"Lean unavailable or timed out: {exc}")
        seconds = round(time.monotonic() - started, 2)
    output = result.stdout + result.stderr
    matches = re.findall(rf"^{marker} \[([^\]]*)\]$", output, re.MULTILINE)
    if result.returncode or len(matches) != 1:
        return dict(valid=False, reason="expected theorem check failed", output=output[-3000:])
    axioms = {name.strip() for name in matches[0].split(",") if name.strip()}
    extra = axioms - STANDARD_AXIOMS
    if extra:
        return dict(valid=False, reason=f"non-standard axioms: {sorted(extra)}", axioms=sorted(axioms))
    return dict(valid=True, axioms=sorted(axioms), seconds=seconds,
                source_sha256=digest, expected_prop=expected_prop, theorem=theorem)
