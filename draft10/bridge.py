"""Check the per-item simulation relation on every bounded loan transition."""

import json
import subprocess
from itertools import product

from specbench.data import digest

from .audit_queue import MAIN
from .queue import CASES, ROOT, alphabet, execute


def table():
    source = (ROOT / "Loan.lean").read_text()
    if any(w in source.split() for w in ("sorry", "admit", "axiom", "native_decide")):
        raise ValueError("unchecked source")
    code = (
        source
        + """
open Loan
def bit (b : Bool) : Nat := if b then 1 else 0
def encode (s : State) : Nat := 4 * bit s.available + 2 * bit s.alice + bit s.bob
#eval show IO Unit from do
  for x in [false,true] do
    for y in [false,true] do
      for z in [false,true] do
        let s : State := ⟨x,y,z⟩
        IO.println (([Call.takeA,.takeB,.undoA,.undoB,.expire,.skip]).map
          (fun a => encode (step true s a)))
"""
    )
    output = subprocess.run(
        ["lean", "--stdin"], input=code, capture_output=True, text=True, check=True
    )
    lines = output.stdout.splitlines()
    if len(lines) != 11 or not all(
        "does not depend on any axioms" in x for x in lines[:3]
    ):
        raise ValueError(output.stdout[:300])
    steps = list(map(json.loads, lines[3:]))
    if any(
        len(row) != 6 or any(type(x) != int or x not in range(8) for x in row)
        for row in steps
    ):
        raise ValueError("bad transition table")
    return {
        "code": digest(code),
        "version": subprocess.check_output(["lean", "--version"], text=True).strip(),
        "theorems": lines[:3],
        "edges": steps,
    }


def project(q, claims, item):
    return (
        4 * int(item in q) + 2 * int(("A", item) in claims) + int(("B", item) in claims)
    )


def check(n, trace, edges):
    q = list(range(1, n + 1))
    claims = []
    issued = set(q)
    count = 0
    for event in trace:
        a, r, after = event["action"], event["reply"], event["contents"]
        changed = None
        if a == "+" and r == "ok":
            item = after[-1]
            if item in issued:
                raise ValueError("reused identifier")
            issued.add(item)
            # New items enter the abstract model at their first appearance.
            if project(after, event["claims"], item) != 4:
                raise ValueError("initial state")
            new = item
        else:
            new = None
        if a in "AB" and type(r) == int:
            changed = r
        elif a in "ab" and r == "ok":
            changed = after[0]
        elif a == "E" and r == "ok":
            changed = q[0]
        if not (set(after) | {x for _, x in event["claims"]}) <= issued:
            raise ValueError("unissued object")
        for x in issued:
            if x == new:
                continue
            before = project(q, claims, x)
            expected = edges[before]["ABabE".index(a) if x == changed else 5]
            if project(after, event["claims"], x) != expected:
                raise ValueError("abstract transition does not match")
            count += 1
        q, claims = after, event["claims"]
    return count


def main():
    report = table()
    cases = []
    for n, e in CASES:
        count = scripts = 0
        for word in product(alphabet(e), repeat=6):
            trace = execute(n, e, MAIN, "".join(word))
            count += check(n, trace, report["edges"])
            scripts += 1
        cases.append(
            {"capacity": n, "expiry": e, "scripts": scripts, "item_steps": count}
        )
    report["cases"] = cases
    (ROOT / "results").mkdir(exist_ok=True)
    (ROOT / "results/bridge.json").write_text(json.dumps(report, indent=2) + "\n")
    print(sum(x["scripts"] for x in cases), sum(x["item_steps"] for x in cases))


if __name__ == "__main__":
    main()
