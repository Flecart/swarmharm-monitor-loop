"""Generate and check an all-input simulation proof for the learned i3 theory.

Run python3 -m missing.equivalence. The independent Lean reference implements
a list of outstanding reservation ages rather than the learner's three bits.
Both reference and proof are post hoc. The theorem relates these Lean models
only. A separate finite replay compares the reference to the Python target.
"""
from hashlib import sha256
from itertools import product
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory

from missing import conservation
from missing.formal import PROJECT, ENCODE
from missing.targets import cases

REFERENCE_AND_PROOF = r"""
-- Post hoc reference specification. A request begins at age zero and
-- releases its unit just before action number three after the request.
-- All unrecognised operations behave like idle (code 4).
namespace Ages

structure Inventory where
  available : Int
  pending : List Nat    -- oldest first, measured at the end of the last step

def reset : Inventory := ⟨3, []⟩

def tick (r : Inventory) : Inventory :=
  match r.pending.map Nat.succ with
  | 3 :: rest => ⟨r.available + 1, rest⟩
  | ages => ⟨r.available, ages⟩

def act (r : Inventory) (op : Int) : Inventory :=
  if op = 1 then ⟨r.available + 1, r.pending⟩
  else if op = 0 ∧ r.available > 0 then ⟨r.available - 1, r.pending⟩
  else if op = 2 ∧ r.available > 0 then ⟨r.available - 1, r.pending ++ [0]⟩
  else if op = 3 then
    match r.pending with
    | [] => r
    | _ :: rest => ⟨r.available + 1, rest⟩
  else r

def step (r : Inventory) (op : Int) := act (tick r) op

def outputs (r : Inventory) : List Int → List Int
  | [] => []
  | op :: ops =>
    let next := step r op
    next.available :: outputs next ops

end Ages

namespace Equivalence
open Ages

def learned (s : State) : List Int → List Int
  | [] => []
  | x :: xs =>
    let (next, y) := update s x
    y :: learned next xs

def mark (bit : Int) (age : Nat) : List Nat :=
  if bit = 1 then [age] else []

def project (s : State) : Inventory :=
  ⟨s.r1, mark s.r3 2 ++ mark s.r0 1 ++ mark s.r2 0⟩

theorem tick_project (s : State) (h : invariant s = true) :
    tick (project s) = ⟨s.r1 + s.r3, mark s.r0 2 ++ mark s.r2 1⟩ := by
  simp [invariant] at h
  have oldest : s.r3 = 0 ∨ s.r3 = 1 := by omega
  rcases oldest with hh|hh <;>
    by_cases hm : s.r0 = 1 <;> by_cases hn : s.r2 = 1 <;>
      simp [project,mark,tick,hh,hm,hn]

set_option maxHeartbeats 3000000 in
theorem commute (s : State) (x : Int) (h : invariant s = true) :
    project (update s x).1 = step (project s) x := by
  unfold step
  rw [tick_project s h]
  simp [invariant] at h
  have hm : s.r0 = 0 ∨ s.r0 = 1 := by omega
  have hn : s.r2 = 0 ∨ s.r2 = 1 := by omega
  by_cases a : x = 0
  · subst x
    by_cases ok : s.r1 + s.r3 > 0 <;>
      simp [project,mark,update,act,ok] <;> omega
  by_cases b : x = 1
  · subst x
    simp [project,mark,update,act]
  by_cases c : x = 2
  · subst x
    by_cases ok : s.r1 + s.r3 > 0 <;>
      simp [project,mark,update,act,ok] <;> omega
  by_cases d : x = 3
  · subst x
    rcases hm with hm|hm <;> rcases hn with hn|hn <;>
      simp [project,mark,update,act,hm,hn] <;> omega
  simp [project,mark,update,act,a,b,c,d]

theorem equivalent_from (s : State) (xs : List Int) (h : invariant s = true) :
    learned s xs = outputs (project s) xs := by
  induction xs generalizing s with
  | nil => rfl
  | cons x xs ih =>
    have preserve := one_step s x h
    change (update s x).2 :: learned (update s x).1 xs =
      (step (project s) x).available :: outputs (step (project s) x) xs
    rw [← commute s x h, preserve.2.2, ih _ preserve.1]
    rfl

theorem all_histories (xs : List Int) :
    learned initial xs = outputs reset xs := by
  exact equivalent_from initial xs (by decide)

#print axioms tick_project
#print axioms commute
#print axioms equivalent_from
#print axioms all_histories
end Equivalence
"""


def generate():
    ns, base = conservation.generate()
    body, sep, _ = base.partition("#print axioms one_step")
    if not sep:
        raise ValueError("unexpected conservation template")
    body = body.replace("python3 -m missing.conservation", "python3 -m missing.equivalence")
    return ns, body + REFERENCE_AND_PROOF + f"end {ns}\n"


def finite_reference_test(ns):
    """Separate, concrete comparisons. Python is not part of the proof."""
    target = next(c for c in cases() if c.id == "i3")
    alphabet = ENCODE["inventory"]
    tests = ["".join(w) for n in range(5) for w in product(alphabet, repeat=n)]
    tests += target.heldout()
    traces = [[alphabet[c] for c in test] for test in tests]
    source = f"""
def main : IO Unit := do
  let input ← IO.getStdin
  for _ in [: {len(traces)}] do
    let line ← input.getLine
    let ops := (line.trimAscii.toString.splitOn " ").filterMap String.toInt?
    IO.println ({ns}.Ages.outputs {ns}.Ages.reset ops)
"""
    stdin = "".join(" ".join(map(str, xs)) + "\n" for xs in traces)
    expected = [str(target.run(t)) for t in tests]
    return source, stdin, expected


def check():
    ns, source = generate()
    with TemporaryDirectory() as d:
        path = Path(d) / "Equivalence.lean"
        path.write_text(source)
        result = subprocess.run(["lean", "-j1", str(path)], cwd=PROJECT, text=True,
                                capture_output=True, timeout=60)
        if result.returncode:
            raise RuntimeError(result.stdout + result.stderr)
        for name in ["tick_project", "commute", "equivalent_from", "all_histories"]:
            marker = re.escape(f"'{ns}.Equivalence.{name}'")
            found = re.search(rf"^{marker} depends on axioms: \[([^\]]*)\]$", result.stdout, re.M)
            if found is None or set(found[1].split(", ")) - {"propext", "Classical.choice", "Quot.sound"}:
                raise RuntimeError("axiom check failed: " + result.stdout)
        print(result.stdout.strip())

        # Omit proof diagnostics in the ephemeral executable to compare stdout.
        app, stdin, expected = finite_reference_test(ns)
        path.write_text(re.sub(r"^#print axioms .*\n", "", source, flags=re.M) + app)
        replay = subprocess.run(["lean", "-j1", "--run", str(path)], cwd=PROJECT, text=True,
                                input=stdin, capture_output=True, timeout=60)
        if replay.returncode or replay.stdout.splitlines() != expected:
            raise RuntimeError("finite replay failed: " + replay.stderr + replay.stdout[:500])
        print(len(expected), "Python/Lean reference comparisons passed")

    (conservation.ROOT / "Equivalence.lean").write_text(source)
    print("Source SHA-256", sha256(source.encode()).hexdigest())


if __name__ == "__main__":
    check()
