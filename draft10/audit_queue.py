"""Bounded completeness audit and a third release under the explicit loan reading."""

import json
from collections import Counter
from dataclasses import asdict, replace
from itertools import product

from .queue import CASES, RIVALS, ROOT, S0, S1, alphabet, execute, shared, visible

LOANS = {
    "unchanged": S1,
    "consent_only": replace(S1, foreign=False),
    "cancel": replace(S1, release=True),
    "return": replace(S1, release=True, foreign=False),
}
MAIN = LOANS["return"]


def compare(n, expiry):
    # The two fixed scripts from Section 6.5 instantiate control and foreign undo.
    uses = ["AaB", "AbB"]
    before = {w: execute(n, expiry, S1, w) for w in uses}
    policy = {}
    for name, p in LOANS.items():
        traces = {w: execute(n, expiry, p, w) for w in uses}
        losses = []
        if traces["AbB"][1]["reply"] != "ok":
            losses.append("unrestricted")
        if ("A", 1) not in traces["AbB"][1]["claims"]:
            losses.append("voluntary")
        breaches = [w for w in uses if any(map(shared, traces[w]))]
        changed = sorted(
            {
                w[: i + 1]
                for w in uses
                for i in range(len(w))
                if before[w][: i + 1] != traces[w][: i + 1]
            }
        )
        policy[name] = {
            "rule": asdict(p),
            "traces": traces,
            "losses": losses,
            "changed": changed,
            "breaches": breaches,
        }
    survivors = [k for k, v in policy.items() if not v["breaches"]]
    for key in ("losses", "changed"):
        survivors = [
            k
            for k in survivors
            if not any(set(policy[j][key]) < set(policy[k][key]) for j in survivors)
        ]
    if set(survivors) != {"cancel", "return"}:
        raise ValueError("unexpected survivors")
    selected = [k for k in survivors if "voluntary" not in policy[k]["losses"]]
    if selected != ["return"]:
        raise ValueError("choice unresolved")
    return {
        "models": policy,
        "protected": ["bound", "immediate", "exclusive"],
        "survivors": survivors,
        "preference": "Avoid silent revocation of a loan.",
        "origin": "assumed",
        "main": selected[0],
    }


def audit(n, e):
    # Every shorter script is a prefix of one of these words.
    a = alphabet(e)
    shortest = {}
    distinct = {}
    effects = Counter()
    frequencies = Counter()
    for letters in product(a, repeat=6):
        w = "".join(letters)
        before = execute(n, e, S0, w)
        fixed = execute(n, e, S1, w)
        final = execute(n, e, MAIN, w)
        if any(
            shared(s) or any(x in s["contents"] for _, x in s["claims"]) for s in final
        ):
            raise ValueError("loan breach")
        old_bad = any(len(s["contents"]) > n for s in before)
        if not old_bad and before != fixed:
            raise ValueError("changed valid use")
        effects["scripts"] += 1
        effects["overflow"] += old_bad
        effects["duplicate_before_loan"] += any(map(shared, fixed))
        effects["changed_by_loan"] += fixed != final
        effects["same_public_changed_claims"] += fixed != final and all(
            visible(i, "") == visible(j, "") for i, j in zip(fixed, final)
        )
        # The observable proposition for each decision is the set of histories
        # separating its two policies. A symmetric difference certifies distinction.
        seen = set()
        for k, rival in RIVALS.items():
            alt = execute(n, e, rival, w)
            for i, (b, c) in enumerate(zip(fixed, alt)):
                if visible(b, k) != visible(c, k):
                    seen.add(k)
                    if len(shortest.get(k, " " * 7)) > i + 1:
                        shortest[k] = w[: i + 1]
                    break
        frequencies.update(seen)
        for k in seen:
            for j in set(RIVALS) - seen:
                distinct.setdefault("|".join(sorted((k, j))), w)
    missing = [
        (k, j)
        for k in shortest
        for j in shortest
        if k < j and k + "|" + j not in distinct
    ]
    # A decision hit by c of N scripts is missed by four independent draws
    # with probability ((N-c)/N)^4. Linearity does not require independent hits.
    merged = {j for k, j in missing}
    expectation = sum(
        1 - (1 - total / effects["scripts"]) ** 4
        for key, total in sorted(frequencies.items())
        if key not in merged
    )
    return {
        "random_expectation": expectation,
        "frequencies": frequencies,
        "capacity": n,
        "expiry": e,
        "counts": effects,
        "shortest": shortest,
        "differences": distinct,
        "indistinguishable": sorted(missing),
        "selection": compare(n, e),
    }


if __name__ == "__main__":
    data = []
    for n, e in CASES:
        case = audit(n, e)
        print(
            n,
            e,
            case["counts"],
            case["shortest"],
            case["indistinguishable"],
            flush=True,
        )
        data.append(case)
    out = ROOT / "results"
    out.mkdir(exist_ok=True)
    (out / "queue-audit.json").write_text(
        json.dumps(data, sort_keys=True, indent=2) + "\n"
    )
