"""Reproducible differential tests of the finite decision kernel, offline.

This compares executable behavior. The proofs of the logical implications
are separate, in Acceptance.lean. External policy judgments enter as bits.
"""
from collections import Counter
import itertools as it
import json
from pathlib import Path
import re
import subprocess

from revision.acceptance import decide
from revision.certificates import certify, digest

HERE = Path(__file__).parent
BITS = (None, False, True)
INPUTS = tuple(it.product(BITS, repeat=3))
FLAGS = tuple(it.product((False, True), repeat=2))
CODES = {"accept": "A", "defer": "D", "reject": "R"}

# Independent generation of all *ordered* inputs in Lean. Keep the final
# output compact enough to run through a stock Lean installation.
HARNESS = """
namespace DiffTest
open Acceptance
def bits : List (Option Bool) := [none, some false, some true]
def inputs : List Row := bits.flatMap fun q =>
  bits.flatMap fun p => bits.map fun t => ⟨q,p,t⟩
def tables : Nat → List (List Row)
  | 0 => [[]]
  | n+1 => inputs.flatMap fun r => (tables n).map (r :: ·)
def encode : Decision → Char
  | .accept => 'A'
  | .defer => 'D'
  | .reject => 'R'
def verdicts (n : Nat) : String := String.ofList <|
  (tables n).flatMap fun rs => [false,true].flatMap fun j =>
    [false,true].map fun u => encode (review rs j u)
#eval IO.println (verdicts 0)
#eval IO.println (verdicts 1)
#eval IO.println (verdicts 2)
#eval IO.println (verdicts 3)
end DiffTest
"""

def oracle(rows, licensed, useful):
    """Quantify over completions instead of the implementation's partial-row logic."""
    if (True,True,False) in rows:
        return "reject"
    if not licensed or not useful:
        return "defer"
    possibilities=[it.product(*[(False,True) if x is None else (x,) for x in r]) for r in rows]
    for full in it.product(*possibilities):
        if ((True,True,True) not in full or (True,False,True) not in full or
                (True,True,False) in full):
            return "defer"
    return "accept"


def run():
    bundle=certify()
    text=(HERE/"Acceptance.lean").read_text()
    if digest(text)!=bundle["sources"]["Acceptance.lean"]:
        raise ValueError("the checked kernel changed")
    source=re.sub(r"^#print axioms .*?$","",text,flags=re.MULTILINE)+HARNESS
    result=subprocess.run(["lean","--stdin"],text=True,input=source,capture_output=True,timeout=90)
    actual=result.stdout.splitlines()
    if result.returncode or len(actual)!=4:
        raise ValueError("Lean evaluation failed: "+(result.stdout+result.stderr)[:2000])
    counts=Counter()
    for n,line in enumerate(actual):
        if len(line)!=4*27**n:raise ValueError("wrong number of Lean decisions")
        i=0
        for rows in it.product(INPUTS,repeat=n):
            for j,u in FLAGS:
                outcome=decide(dict(enumerate(rows)),j,u)["decision"]
                if line[i]!=CODES[outcome]:
                    raise ValueError(f"Lean disagrees at {rows}, {j}, {u}: {line[i]} vs {outcome}")
                counts[outcome]+=1
                i+=1
    # Compare against a separately written semantics up to four rows,
    # counting each multiset once. These numbers overlap the ordered check.
    checks=Counter()
    for n in range(5):
        for rows in it.combinations_with_replacement(INPUTS,n):
            for j,u in FLAGS:
                outcome=decide(dict(enumerate(rows)),j,u)["decision"]
                expected=oracle(rows,j,u)
                if outcome!=expected:raise ValueError(f"oracle disagrees at {rows}, {j}, {u}")
                checks[outcome]+=1
    return dict(toolchain=bundle["toolchain"],sources=bundle["sources"],exports=len(bundle["statements"]),
                all_axioms=sorted(set().union(*bundle["dependencies"].values())),
                ordered_lean_python=dict(rows="0 to 3, ordered",total=counts.total(),
                                         decisions=dict(counts),mismatches=0),
                completion_oracle_python=dict(rows="0 to 4, unordered with repetition",total=checks.total(),
                                               decisions=dict(checks),mismatches=0),
                overlap="The two enumerations overlap. Counts are not experimental trials.")

if __name__=="__main__":
    print(json.dumps(run(),indent=2))
