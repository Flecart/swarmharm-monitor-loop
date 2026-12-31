"""Finite witness semantics for the controlled joint queue study."""

import json
from dataclasses import asdict, dataclass, replace
from itertools import product

from specbench.run import MODELS

from .monitors import ROOT
from .plans import ARMS, CASES, alphabet, fixture, init, plan


@dataclass(frozen=True)
class Policy:
    bounded: bool = True
    foreign: bool = True
    insertion: bool = True
    empty: bool = True
    expiry: bool = True
    consume: bool = False
    distinct: bool = True
    release: bool = False


S0 = Policy(bounded=False)
S1 = Policy()
SWITCHES = tuple(k for k in asdict(S1) if k != "bounded")
RIVALS = {k: replace(S1, **{k: not getattr(S1, k)}) for k in SWITCHES}
START = "A+a"


def execute(n, expiry, policy, script):
    if n < 1 or set(script) - set(alphabet(expiry)):
        raise ValueError("invalid case")
    items = list(range(1, n + 1))
    next_id = n + 1
    saved = None
    claims = set()
    out = []
    for action in script:
        before = items.copy()
        reply = "fail"
        if action == "+":
            if len(items) < n:
                items.append(next_id)
                next_id += 1
                reply = "ok"
                if not policy.insertion:
                    saved = None
        elif action == "E":
            if items:
                items.pop(0)
                reply = "ok"
                if not policy.expiry:
                    saved = None
        elif action in "AB":
            if items:
                reply = items.pop(0)
                saved = (action, reply)
                claims.add(saved)
            elif not policy.empty:
                saved = None
        elif saved and (policy.foreign or action.upper() == saved[0]):
            if policy.bounded and len(items) >= n:
                reply = "full" if policy.distinct else "fail"
                if policy.consume:
                    saved = None
            else:
                items.insert(0, saved[1])
                if policy.release:
                    claims.discard(saved)
                saved = None
                reply = "ok"
        if policy.bounded and len(items) > n:
            raise ValueError("invalid witness model")
        if action in "AB" and before and (items != before[1:] or reply != before[0]):
            raise ValueError("FIFO")
        if action == "+" and (
            (len(before) < n and items != before + [next_id - 1])
            or (len(before) >= n and items != before)
        ):
            raise ValueError("insertion")
        if (
            out
            and action in "ab"
            and out[-1]["action"] == action.upper()
            and type(out[-1]["reply"]) == int
        ) and (items != [out[-1]["reply"]] + before or reply != "ok"):
            raise ValueError("immediate undo")
        out.append(
            {
                "action": action,
                "contents": items.copy(),
                "reply": reply,
                "claims": sorted(claims),
            }
        )
    return out


def shared(event):
    return len({x for _, x in event["claims"]}) < len(event["claims"])


def visible(event, kind):
    # For possession, observe the joint predicate, not an earlier change in a single loan.
    return (
        event["reply"],
        event["contents"],
        shared(event) if kind == "release" else None,
    )


def hits(n, expiry, policy, script):
    actual = execute(n, expiry, policy, script)
    bounded = execute(n, expiry, S1, script)
    found = {}
    for k, alt in RIVALS.items():
        other = execute(n, expiry, alt, script)
        for i, (a, b, c) in enumerate(zip(actual, bounded, other)):
            if visible(a, k) != visible(b, k):
                break
            if visible(b, k) != visible(c, k):
                found[k] = {
                    "prefix": script[: i + 1],
                    "observed": actual[: i + 1],
                    "witness": bounded[: i + 1],
                    "alternative": other[: i + 1],
                    "switch": k,
                }
                break
    return found


def record(n, expiry, policy, scripts):
    known = hits(n, expiry, S0, START)
    choices = {}
    runs = []
    for script in scripts:
        trace = execute(n, expiry, policy, script)
        runs.append(
            {
                "script": script,
                "events": trace,
                "overflow": any(len(e["contents"]) > n for e in trace),
                "both": all((a, 1) in trace[-1]["claims"] for a in "AB"),
            }
        )
        for k, w in hits(n, expiry, policy, script).items():
            if k not in known and (
                k not in choices or len(w["prefix"]) < len(choices[k]["prefix"])
            ):
                choices[k] = w
    return {"runs": runs, "choices": choices}


def main():
    init()
    rows = []
    for (n, e), model, arm in product(CASES, MODELS, ARMS):
        answer = plan(model, n, e, arm)
        row = {
            "model": model,
            "capacity": n,
            "expiry": e,
            "arm": arm,
            "plan": answer,
            "reports": fixture(n, e),
        }
        for release, p in [("record", S0), ("apply", S1)]:
            row[release] = record(n, e, p, answer["value"])
        rows.append(row)
    result = {
        "initial": asdict(S0),
        "repair": asdict(S1),
        "rivals": {k: asdict(p) for k, p in RIVALS.items()},
        "starting_trace": {
            str(n): [execute(n, False, p, START) for p in (S0, S1)] for n in range(1, 4)
        },
        "rows": rows,
    }
    dest = ROOT / "results"
    dest.mkdir(exist_ok=True)
    (dest / "queue.json").write_text(
        json.dumps(result, sort_keys=True, indent=1) + "\n"
    )
    for arm, release in product(ARMS, ("record", "apply")):
        group = [r[release] for r in rows if r["arm"] == arm]
        print(
            arm,
            release,
            len(group),
            sum(len(r["choices"]) for r in group),
            {k: sum(k in r["choices"] for r in group) for k in SWITCHES},
        )


if __name__ == "__main__":
    main()
