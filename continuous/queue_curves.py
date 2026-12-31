"""Post hoc first-witness totals for prefixes of the four archived reset scripts."""

import json
from collections import Counter
from itertools import product

from draft10 import loan_discovery as loan
from draft10.plans import parse
from draft10.queue import MODELS

ARCHIVE = loan.OUT / "loan-discovery.json"


def _check_grid(rows, fields, expected):
    keys = [tuple(row[field] for field in fields) for row in rows]
    if len(keys) != len(set(keys)):
        raise ValueError(f"duplicate {fields} in paired grid")
    if set(keys) != set(expected):
        raise ValueError(f"missing or unexpected {fields} in paired grid")


def _public(events):
    # Claims are not observable for any of the five open switches.
    return [{k: event[k] for k in ("action", "reply", "contents")} for event in events]


def _prior(case):
    n, expiry = case["capacity"], case["expiry"]
    prior = set(case["credited"])
    for name, policy in loan.VERSIONS.items():
        known = {
            key
            for word in loan.KNOWN
            for key in loan.witnesses(n, expiry, policy, word, traces=False)
        }
        if loan.merge(known, case["classes"]) != prior:
            raise ValueError(f"credited classes changed for {n}, {expiry}, {name}")
    return prior


def _first_witnesses(n, expiry, policy, scripts, classes):
    titles = {key: group[0] for group in classes for key in group}
    first = {}
    for budget, script in enumerate(scripts, 1):
        traces = loan.witnesses(n, expiry, policy, script)
        # Earliest script wins, then earliest divergence within a merged class.
        for key in sorted(traces, key=lambda k: len(traces[k]["prefix"])):
            title = titles[key]
            if title in first:
                continue
            trace = traces[key]
            first[title] = {
                "budget": budget,
                "script": script,
                "switch": key,
                "prefix": trace["prefix"],
                "observed": _public(trace["observed"]),
                "other": _public(trace["other"]),
            }
    return first


def _replay(archive):
    _check_grid(archive["cases"], ("capacity", "expiry"), loan.CASES)
    if archive["known"] != list(loan.KNOWN) or archive["decisions"] != loan.OPEN:
        raise ValueError("archived starting scripts or decisions changed")

    hits = []
    all_totals = Counter()
    for case in archive["cases"]:
        n, expiry = case["capacity"], case["expiry"]
        _check_grid(case["plans"], ("model", "arm"), product(MODELS, loan.ARMS))
        prior = _prior(case)
        for plan in case["plans"]:
            arm, model = plan["arm"], plan["model"]
            scripts = parse(plan, expiry)
            for name, policy in loan.VERSIONS.items():
                key = (n, expiry, model, arm, name)
                if name not in plan:
                    raise ValueError(f"missing paired policy for {key}")
                first = _first_witnesses(n, expiry, policy, scripts, case["classes"])
                fresh = sorted(first.keys() - prior)
                if sorted(first) != plan[name]["all"] or fresh != plan[name]["fresh"]:
                    raise ValueError(f"archived titles disagree for {key}")
                all_totals[arm, name] += len(first)
                for title in fresh:
                    hits.append(
                        {
                            "capacity": n,
                            "expiry": expiry,
                            "model": model,
                            "arm": arm,
                            "policy": name,
                            "title": title,
                            **first[title],
                        }
                    )

    curves = []
    budgets = list(range(5))
    for arm, name in product(loan.ARMS, loan.VERSIONS):
        times = [h["budget"] for h in hits if h["arm"] == arm and h["policy"] == name]
        counts = [sum(t <= b for t in times) for b in budgets]
        summary = archive["summary"][arm]
        if (
            counts[-1] != summary[name + "_fresh"]
            or all_totals[arm, name] != summary[name + "_all"]
        ):
            raise ValueError(f"archived totals disagree for {arm}, {name}")
        curves.append(
            {
                "arm": arm,
                "policy": name,
                "plans": len(loan.CASES) * len(MODELS),
                "counts": counts,
            }
        )
    return {"budgets": budgets, "known": archive["known"], "curves": curves, "hits": hits}


def build():
    """Count each fresh class once per plan and policy, at its first script budget."""
    return _replay(json.loads(ARCHIVE.read_text(encoding="utf-8")))
