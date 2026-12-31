"""Verify the stored Appendix F receipts and optionally recheck the Lean file.

The saved transcript is a record of a kernel run, not a substitute for one.
Use --live with Lean 4.34.1 and the Dovetail resource limiter for that run.
"""
import argparse
import hashlib
from pathlib import Path
import re
import subprocess
import sys

BASE = Path(__file__).resolve().parent
LEAN = BASE / "AppendixF.lean"
AUDIT = BASE / "AppendixF-audit.txt"
SOURCE_HASH = "722c9fe4d11deb2e998832d0b5fc63b66a4c01d4e2c5cb9625b0b6d13e1372fd"
STATEMENTS_HASH = "e94e30c6f2d4e8b4d330419c2478c1ccdbfcb2714c14a5f8a0bcacb5d5ead1bd"
PDF_HASH = "4a2ec1be49bd89af51ba589d2a6aa4b4f7bd526ce87c86d6afbfa076daefec34"
GOALS = ("five","omitBound","omitInsert","omitRetain","omitRestore","omitKeep","sameLog")
LEAN_VERSION = "4.34.1"

def require(ok, msg):
    if not ok:
        raise SystemExit(msg)

def digest(b):
    return hashlib.sha256(b).hexdigest()

def validate_source(text, pdf):
    src = LEAN.read_text()
    require(digest(LEAN.read_bytes()) == SOURCE_HASH, "AppendixF.lean differs from audited source")
    part = src.split("\nnamespace AppendixF\n",1)[0].split()
    require(digest(" ".join(part).encode()) == STATEMENTS_HASH, "Original propositions changed")
    for goal in GOALS:
        require(src.count(f"\ntheorem {goal}_checked : {goal} :=") == 1, f"Wrong type for {goal}")
        require(src.count(f"\n#print axioms AppendixF.{goal}_checked\n") == 1, f"Missing audit for {goal}")
    if pdf:
        require(digest(pdf.read_bytes()) == PDF_HASH, "The supplied PDF differs from the original draft 10")
    if text:
        page = text.read_text().split("\f")[31]
        excerpt = page[page.index("inductive Call where"):].rsplit("-- unchecked",1)[0]
        excerpt = excerpt.replace("’", "'").replace("-- unchecked", "")
        require(part == excerpt.split(), "Transcribed definitions differ from page 32")
        print("Verified the full sequence of", len(part), "whitespace-separated fields from Appendix F.")
    print("Source and declaration types verified.")

def run_limited(limiter, *args):
    cmd = [sys.executable,str(limiter),"--","lean",*args]
    return subprocess.run(cmd, check=True, stdout=subprocess.PIPE, text=True, cwd=BASE).stdout

def validate_receipt(receipt):
    lines = receipt.strip().splitlines()
    require(lines[0] == "sha256  " + SOURCE_HASH, "Source hash mismatch in transcript")
    require(lines[1].startswith("Lean (version " + LEAN_VERSION + ","), "Wrong Lean version")
    require(len(lines) == len(GOALS) + 2, "Unexpected output or missing theorems")
    for goal,line in zip(GOALS,lines[2:],strict=True):
        prefix = f"'AppendixF.{goal}_checked' depends on axioms: "
        require(line.startswith(prefix), "Unexpected theorem in transcript")
        require(re.fullmatch(r"\[[A-Za-z., ]+\]",line[len(prefix):]), "Unexpected axiom output")
        deps = set(line[len(prefix)+1:-1].split(", "))
        allowed = {"propext"} if goal == "sameLog" else {"propext","Classical.choice","Quot.sound"}
        require(deps == allowed, f"Unexpected axioms for {goal}")
    print("Checked the seven axiom reports.")

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pdf", type=Path, help="Original -10.pdf for a file identity check")
    parser.add_argument("--text", type=Path, help="Draft 10 text with form feeds between pages")
    parser.add_argument("--live", action="store_true", help="Invoke the Lean kernel")
    parser.add_argument("--limiter", type=Path, default=Path.home()/"dovetail-demo"/"scripts"/"resource_limited_run.py")
    opt = parser.parse_args()
    validate_source(opt.text, opt.pdf)
    saved = AUDIT.read_text()
    validate_receipt(saved)
    if opt.live:
        runner = opt.limiter.resolve(strict=True)
        version = run_limited(runner, "--version").strip()
        checked = run_limited(runner, LEAN.name)
        live = "sha256  " + SOURCE_HASH + "\n" + version + "\n" + checked
        validate_receipt(live)
        require(live.splitlines()[2:] == saved.splitlines()[2:], "Lean and saved transcript disagree")
        print("All seven Lean kernel checks reproduced.")
    else:
        print("Read the archived transcript only. Add --live for a fresh Lean kernel check.")

if __name__ == "__main__":
    main()
