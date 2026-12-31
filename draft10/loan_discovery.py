"""Re-use each queue plan under two bounded semantics. This is post hoc."""

import json
from collections import Counter
from dataclasses import replace
from functools import cache
from itertools import product

from .audit_queue import MAIN
from .queue import ARMS, CASES, ROOT, S1, START, SWITCHES, alphabet, execute, visible

OUT = ROOT / "results"
VERSIONS = {"shared": S1, "loan": MAIN}
OPEN = sorted(set(SWITCHES) - {"foreign", "release"})
KNOWN = (START, "AaB", "AbB")


@cache
def alternatives(policy):
    return {k: replace(policy, **{k: not getattr(policy, k)}) for k in OPEN}


def witnesses(n, expiry, policy, word, traces=True):
    base = execute(n, expiry, policy, word)
    found = {}
    for k, alt in alternatives(policy).items():
        other = execute(n, expiry, alt, word)
        for i, (a, b) in enumerate(zip(base, other, strict=True), 1):
            if visible(a, k) != visible(b, k):
                found[k] = (
                    {"prefix": word[:i], "observed": base[:i], "other": other[:i]}
                    if traces
                    else True
                )
                break
    return found


def classes(patterns):
    """Two discovered decisions coincide iff every observed hit set contains both or neither."""
    partitions = {}
    names = sorted(set().union(*patterns))
    for k in names:
        profile = tuple(k in p for p in patterns)
        partitions.setdefault(profile, []).append(k)
    return list(partitions.values())


def merge(words, partitions):
    return {group[0] for group in partitions if set(group) & set(words)}


def analyze(n, e, rows, audit):
    patterns = {ver: set() for ver in VERSIONS}
    pairs = Counter()
    example = {}
    known = {}
    for ver, policy in VERSIONS.items():
        known[ver] = set().union(*(witnesses(n, e, policy, w) for w in KNOWN))
    for steps in product(alphabet(e), repeat=6):
        word = "".join(steps)
        hits = {}
        for ver, policy in VERSIONS.items():
            hits[ver] = frozenset(witnesses(n, e, policy, word, False))
            patterns[ver].add(hits[ver])
        key = tuple(hits.values())
        pairs[key] += 1
        example.setdefault(key, word)
    partitions = {
        ver: classes(sorted(map(sorted, seen))) for ver, seen in patterns.items()
    }
    if partitions["shared"] != partitions["loan"]:
        raise ValueError("different observation classes require manual review")
    groups = partitions["shared"]
    if sum(pairs.values()) != audit["counts"]["scripts"]:
        raise ValueError("incomplete audit")
    for k in OPEN:
        if sum(count for (shared, _), count in pairs.items() if k in shared) != audit[
            "frequencies"
        ].get(k, 0):
            raise ValueError("shared replay disagrees with prior exhaustive audit")
    credited = {ver: merge(items, groups) for ver, items in known.items()}
    if credited["shared"] != credited["loan"]:
        raise ValueError("unequal starting budgets")
    prior = credited["shared"]
    possible = Counter()
    examples = {}

    def direction(delta):
        return "gained" if delta > 0 else "lost" if delta < 0 else "tied"

    for pair, count in pairs.items():
        old, new = (merge(s, groups) - prior for s in pair)
        result = direction(len(new) - len(old))
        possible[result] += count
        if result not in examples:
            examples[result] = {
                "word": example[pair],
                "shared": sorted(old),
                "loan": sorted(new),
            }
    details = []
    for row in rows:
        if (row["capacity"], row["expiry"]) != (n, e):
            continue
        scripts = row["plan"]["value"]
        entry = {"arm": row["arm"], "model": row["model"], "scripts": scripts}
        for ver, policy in VERSIONS.items():
            shortest = {}
            for w in scripts:
                for k, trace in witnesses(n, e, policy, w).items():
                    if k not in shortest or len(trace["prefix"]) < len(
                        shortest[k]["prefix"]
                    ):
                        shortest[k] = trace
            labels = merge(shortest, groups)
            if ver == "shared" and set(shortest) != (
                set(row["apply"]["choices"]) & set(OPEN)
            ):
                raise ValueError("plan changed")
            entry[ver] = {
                "all": sorted(labels),
                "fresh": sorted(labels - prior),
                "evidence": shortest,
            }
        entry["direction"] = direction(
            len(entry["loan"]["fresh"]) - len(entry["shared"]["fresh"])
        )
        details.append(entry)
    return {
        "capacity": n,
        "expiry": e,
        "classes": groups,
        "credited": sorted(prior),
        "scripts": dict(possible),
        "examples": examples,
        "plans": details,
    }


def main():
    rows = json.loads((OUT / "queue.json").read_text())["rows"]
    audit = json.loads((OUT / "queue-audit.json").read_text())
    cases = []
    for (n, e), ref in zip(CASES, audit, strict=True):
        if (n, e) != (ref["capacity"], ref["expiry"]):
            raise ValueError("wrong configuration")
        case = analyze(n, e, rows, ref)
        cases.append(case)
        print(n, e, case["scripts"], case["examples"], flush=True)
    summary = {}
    for arm in ARMS:
        plans = [row for c in cases for row in c["plans"] if row["arm"] == arm]
        if len(plans) != 18:
            raise ValueError("incomplete arm")
        stats = {
            v + "_" + name: sum(len(row[v][name]) for row in plans)
            for v in VERSIONS
            for name in ("all", "fresh")
        }
        stats.update(
            {
                d: sum(row["direction"] == d for row in plans)
                for d in ("gained", "tied", "lost")
            }
        )
        summary[arm] = stats
        print(arm, stats)
    result = {"summary": summary, "cases": cases, "known": KNOWN, "decisions": OPEN}
    (OUT / "loan-discovery.json").write_text(
        json.dumps(result, sort_keys=True, indent=1) + "\n"
    )


if __name__ == "__main__":
    main()
