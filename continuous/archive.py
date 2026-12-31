"""Descriptive first witnesses in the independent audit; read data, never run it."""

import csv
import hashlib
import io
import json
from collections import Counter, defaultdict
from operator import itemgetter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "automated-formal-discovery"
AUDIT = ROOT / "audit-astra/property-audit"
RUN = ROOT / "benchmark/run_2026-12-27"
LAST_CLOSED = {
    "01-reservations": 4,
    "02-builds": 3,
    "03-expenses": 4,
    "04-applications": 4,
    "05-facilities": 3,
}


def _index(rows, *fields):
    key = itemgetter(*fields)
    result = {}
    for row in rows:
        k = key(row)
        if k in result:
            raise ValueError(f"duplicate {fields}: {k}")
        result[k] = row
    return result


def _closed(versions):
    loop = (r for r in versions if r["method"] == "loop")
    snapshots = _index(loop, "scenario", "version")
    closed = {
        k: int(r["registered"]) for k, r in snapshots.items() if r["closed"] == "True"
    }
    expected = {(s, f"v{v}") for s, n in LAST_CLOSED.items() for v in range(1, n + 1)}
    if closed.keys() != expected:
        raise ValueError(f"unexpected closed coverage: {closed.keys() ^ expected}")
    return closed


def _qualifies(row, scope):
    if row["status"] not in ("protected", "adopted"):
        return False
    if row["norm"] == "forbidden":
        return scope == "can" and (row["good"] or 0) > 0
    return scope == "always" and (row["bad"] or 0) > 0


def _check_raw(raw, row, scope):
    # Later registers can contain verdicts for older versions. Use this snapshot only.
    verdict = raw["verdict"].get(row["version"][1:], {})
    if (
        raw["name"] != row["name"]
        or raw["kind"] != scope
        or raw["status"] != row["status"]
        or (raw.get("norm") or "") != row["norm"]
        or any(verdict.get(k) != row[k] for k in ("good", "bad"))
    ):
        key = row["scenario"], row["version"], row["id"]
        raise ValueError(f"register disagreement: {key}")


def _summarize(closed, hits):
    groups = defaultdict(list)
    for row, label, scope in hits:
        group = label.strip() or "_" + row["name"]
        hit = {k: row[k] for k in ("id", "name", "status", "norm", "good", "bad")}
        hit.update(version=int(row["version"][1:]), scope=scope)
        groups[row["scenario"], group].append(hit)
    witnesses = []
    for (scenario, group), evidence in sorted(groups.items()):
        evidence.sort(key=itemgetter("version", "id"))
        witnesses.append(
            {
                "scenario": scenario,
                "duplicate_group": group,
                "first_version": evidence[0]["version"],
                "ids": sorted({e["id"] for e in evidence}),
                "evidence": evidence,
            }
        )
    coverage = Counter(int(v[1:]) for _, v in closed)
    first = Counter(w["first_version"] for w in witnesses)
    curve = []
    cumulative = 0
    for v in sorted(coverage):
        cumulative += first[v]
        curve.append(
            dict(version=v, scenarios=coverage[v], new=first[v], cumulative=cumulative)
        )
    return {"curve": curve, "qualifying_rows": len(hits), "witnesses": witnesses}


def build():
    """Return a JSON-ready summary. raw_checked_rows counts qualifying rows verified."""
    hashes = {}

    def read(path):
        data = path.read_bytes()
        hashes[path.relative_to(ROOT).as_posix()] = hashlib.sha256(data).hexdigest()
        return data

    def table(name):
        return csv.DictReader(io.StringIO(read(AUDIT / f"{name}.csv").decode("utf-8")))

    closed = _closed(table("versions"))
    lineages = _index(table("lineages"), "scenario", "id")
    matching = _index(table("matching"), "scenario", "id")
    if lineages.keys() != matching.keys():
        raise ValueError("lineage and matching coverage disagree")
    history = defaultdict(list)
    for row in table("history"):
        history[row["scenario"], row["version"]].append(row)

    limitations = [
        "Post hoc groups of recorded run counts, not replayed proofs or distinct bugs. "
        "Blank counts and Lean-only evidence do not qualify.",
        "Only v1-v3 cover all five scenarios. v4 is not comparable: three closed "
        "scenarios add to the five-scenario total. No closed v5.",
    ]
    hits = []
    checked = 0
    for (s, v), count in sorted(closed.items()):
        rows = _index(history[s, v], "id")
        ids = {
            i
            for (scenario, i), r in lineages.items()
            if scenario == s and v in r["snapshots"].split()
        }
        if len(rows) != count or rows.keys() != ids:
            raise ValueError(f"history coverage mismatch: {s} {v}")
        path = RUN / s / "loop" / v / "register.json"
        raw = None
        if path.is_file():
            raw = _index(json.loads(read(path)), "id")
            if raw.keys() != ids:
                raise ValueError(f"register coverage mismatch: {s} {v}")
        else:
            limitations.append(f"Missing register: {s} {v}; audit CSV only.")
        for i, row in rows.items():
            lineage, match = lineages[s, i], matching[s, i]
            if not row["name"] == lineage["name"] == match["name"]:
                raise ValueError(f"name mismatch: {s} {v} {i}")
            scope = lineage["scope"]
            for k in ("good", "bad"):
                row[k] = int(row[k]) if row[k] else None
            if raw is not None:
                _check_raw(raw[i], row, scope)
            if _qualifies(row, scope):
                checked += raw is not None
                hits.append((row, match["duplicate_group"], scope))
    return {
        **_summarize(closed, hits),
        "raw_checked_rows": checked,
        "source_sha256": hashes,
        "limitations": limitations,
    }
