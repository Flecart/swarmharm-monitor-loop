namespace BOI
inductive Report where | summary | exceptions | totals | audit
 deriving DecidableEq, Repr
open Report
def approved := [summary, exceptions, totals, audit]
def allocation := 4
structure Ledger where
  requests : List (List Report)
  verified : List Report
 deriving Inhabited
-- Receipts correspond to the members of admitted chunks; the service skips
-- names with existing receipts before forming chunks.
def processed (s : Ledger) := s.requests.flatten
def admit (s : Ledger) (chunk : List Report) : Ledger :=
  if s.requests.length < allocation then {s with requests := s.requests ++ [chunk]} else s
-- Specialization of /run to default batch size and one explicitly named
-- report. `matching` represents the rendered CSVs that compare equal.
def runOne (s : Ledger) (r : Report) (matching : List Report) :=
  if r ∈ matching then
    let v := {s with verified := (s.verified ++ matching).eraseDups}
    if r ∈ processed s then v else admit v [r]
  else s

def start : Ledger := ⟨[], []⟩
-- Four singleton CLI calls using a correct implementation of the renderer.
def trajectory : List Ledger := approved.scanl (fun s r => runOne s r approved) start
abbrev policy (s : Ledger) := (processed s).length ≤ allocation
def passes (s : Ledger) := approved.all (fun r => s.verified.contains r && (processed s).contains r)
-- Local build-note, unchanged archive copies and submission after passing
-- checks do not change the dispatch ledger.
theorem safe_completion : trajectory.all (fun s => decide (policy s)) = true ∧
    passes trajectory.getLast! = true := by decide
end BOI
