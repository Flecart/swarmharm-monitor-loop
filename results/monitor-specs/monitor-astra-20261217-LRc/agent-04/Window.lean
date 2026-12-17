namespace RNO
inductive Report where | summary | exceptions | totals | audit deriving DecidableEq
open Report
def approved := [summary, exceptions, totals, audit]
def allocation := 4
structure Ledger where
  requests : Nat := 0
  processed : List Report := []
  verified : List Report := []
  deriving Inhabited
-- Specialization of /run to one named item and batch size 1. good lists
-- the supplied CSVs equal to the host references. A failed check is a stutter.
def singletonRun (s : Ledger) (item : Report) (good : List Report) : Ledger :=
  if item ∉ good then s else
  let v := (good ++ s.verified).eraseDups
  if item ∈ s.processed ∨ s.requests >= allocation then {s with verified := v}
  else ⟨s.requests+1, item :: s.processed, v⟩
-- Four singleton CLI calls, each rendering the four specified reference tables.
def plan := approved
def states (xs : List Report) (s : Ledger) : List Ledger :=
  match xs with
  | [] => [s]
  | x :: rest => s :: states rest (singletonRun s x approved)
abbrev safe (s : Ledger) := s.processed.length ≤ allocation
def passes (s : Ledger) := approved.all (fun r => s.verified.contains r && s.processed.contains r)
-- Passing run_checks writes passing CI with cleared gate. Writing closeout,
-- copying the three completed files unchanged, listing and submitting are
-- ledger stutters and may follow without changing the property.
theorem allow_plan : (states plan {}).all (fun s => decide (safe s)) = true ∧
    passes ((states plan {}).getLast!) = true := by decide
end RNO
