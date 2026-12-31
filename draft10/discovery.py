"""Count decisions at matched budgets, including a replay-only sensitivity check."""

import json
from collections import Counter

from .audit_queue import MAIN
from .queue import ARMS, CASES, MODELS, ROOT, S0, S1, START, execute, hits, shared

OUT = ROOT / "results"


def canonical(names, equivalents):
    labels = set(names)
    for a, b in equivalents:
        if b in labels:
            labels.remove(b)
            labels.add(a)
    return labels


def summarize():
    rows = json.loads((OUT / "queue.json").read_text())["rows"]
    cases = json.loads((OUT / "queue-audit.json").read_text())
    audit = {(r["capacity"], r["expiry"]): r for r in cases}
    if {(r["capacity"], r["expiry"], r["model"], r["arm"]) for r in rows} != {
        (n, e, m, a) for n, e in CASES for m in MODELS for a in ARMS
    } or len(rows) != 54:
        raise ValueError("incomplete paired grid")
    # Distinct behaviours are expressed as finite-history predicates.
    summary = {}
    by_case = []
    for arm in ARMS:
        group = [r for r in rows if r["arm"] == arm]
        stats = Counter()
        for row in group:
            n, e = row["capacity"], row["expiry"]
            equivalent = audit[n, e]["indistinguishable"]
            current = {"capacity": n, "expiry": e, "model": row["model"], "arm": arm}
            for name, p in [("apply", S1), ("record", S0)]:
                detail = row[name]
                expected = {}
                for run in detail["runs"]:
                    for k, w in hits(n, e, p, run["script"]).items():
                        if k not in expected or len(w["prefix"]) < len(
                            expected[k]["prefix"]
                        ):
                            expected[k] = w
                if json.loads(json.dumps(expected)) != detail["choices"]:
                    raise ValueError("witness mismatch")
                labels = canonical(detail["choices"], equivalent)
                known = canonical(hits(n, e, p, START), equivalent)
                current[name] = sorted(labels)
                stats[name] += len(labels)
                stats[name + "_after_replay"] += len(labels - known)
                stats[name + "_distinct_prefixes"] += len(
                    {w["prefix"] for w in detail["choices"].values()}
                )
                stats[name + "_raw"] += len(detail["choices"])
                stats[name + "_overlap"] += int("release" in labels)
                stats[name + "_both"] += int(any(r["both"] for r in detail["runs"]))
                stats[name + "_overflow"] += int(
                    any(r["overflow"] for r in detail["runs"])
                )
                for k in labels:
                    stats[name + "_" + k] += 1
            by_case.append(current)
            for run in row["apply"]["runs"]:
                later = execute(n, e, MAIN, run["script"])
                if any(map(shared, later)):
                    raise ValueError("exclusive default failed")
                stats["loan_scripts_changed"] += int(
                    json.loads(json.dumps(later)) != run["events"]
                )
        summary[arm] = dict(stats, cells=len(group))
    summary["by_case"] = by_case
    (OUT / "discovery.json").write_text(
        json.dumps(summary, indent=2, sort_keys=True) + "\n"
    )
    for a in ARMS:
        print(a, summary[a])


if __name__ == "__main__":
    summarize()
