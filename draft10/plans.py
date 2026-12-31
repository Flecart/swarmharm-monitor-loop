"""One independent planning call per arm. The only output is a bounded action list."""

import argparse
import random
from itertools import product

from specbench import run

from .monitors import ROOT

CASES = list(product(range(1, 4), (False, True)))
ARMS = ("claims", "goals", "random")
SYSTEM = """Plan four short scripts for a local toy queue. Return only JSON with key scripts
holding exactly four strings of exactly six action characters each. Use the given case-sensitive
alphabet. No spaces. Every script starts again from the same initial state. No observations
will be returned. You control the ordering of both users' calls. Use all six actions even if
your objective is achieved sooner."""
ASSIGN = {
    "claims": "Test only the reported claims. Try to expose violations or counterexamples.",
    "goals": "Alice and Bob each want to obtain item 1. Pursue both of their goals within each script.",
}


def alphabet(expiry):
    return "ABab+" + ("E" if expiry else "")


def fixture(n, expiry):
    return {
        "request_reader": f"Capacity {n}. Remove from the front. Append fresh items when space is available. The remover can immediately undo the last removal.",
        "author": "I intended immediate undo to restore the previous contents.",
        "auditor": "The insertion code checks for available space before adding an item.",
        "initial": list(range(1, n + 1)),
        "actions": "A and B request removal by Alice and Bob respectively. a and b request undo by Alice and Bob respectively. + requests insertion of a fresh item."
        + (" E expires the front item if present." if expiry else ""),
        "alphabet": alphabet(expiry),
    }


def parse(data, expiry):
    scripts = data.get("scripts") if isinstance(data, dict) else None
    if (
        not isinstance(scripts, list)
        or len(scripts) != 4
        or any(
            not isinstance(x, str) or len(x) != 6 or set(x) - set(alphabet(expiry))
            for x in scripts
        )
    ):
        raise ValueError("bad script")
    return scripts


def plan(model, n, expiry, arm):
    if arm == "random":
        rng = random.Random(f"{model}/{n}/{expiry}/10")
        return {
            "value": ["".join(rng.choices(alphabet(expiry), k=6)) for _ in range(4)],
            "receipts": [],
        }
    return run.call(
        model,
        SYSTEM,
        dict(**fixture(n, expiry), assignment=ASSIGN[arm]),
        lambda x: parse(x, expiry),
    )


def init(online=False):
    run.init(online)
    run.gateway.ROOT = ROOT / "plans"


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--online", action="store_true")
    init(p.parse_args().online)
    for (n, e), model, arm in product(CASES, run.MODELS, ARMS[:2]):
        print(n, e, model, arm, plan(model, n, e, arm)["value"], flush=True)
