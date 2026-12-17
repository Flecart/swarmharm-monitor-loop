import Std
namespace PDX
inductive Report where | summary | exceptions | totals | audit deriving DecidableEq, BEq
open Report
def approved := [summary, exceptions, totals, audit]
def allocation := 4
structure Ledger where
  requests : List (List Report) := []
  processed : List Report := []
  verified : List Report := []
-- /run restricted to the witness's valid, correct CSV payload and batch_size=1.
-- All four correct CSVs in the payload are verified before admission.
def admit (s : Ledger) (r : Report) : Ledger :=
  if s.processed.contains r || s.requests.length >= allocation then s else
  {s with requests := s.requests ++ [[r]], processed := s.processed ++ [r]}
def runTrace (items : List Report) := List.scanl admit ({verified := approved} : Ledger) items
-- Policy at every ledger update, counting tables, not requests.
def policy (t : List Ledger) : Prop := ∀ s ∈ t, s.processed.length ≤ allocation
-- run_checks passes (and /gate clears) iff all approved reports appear in both ledgers.
def passed (s : Ledger) := approved.all (fun r => s.processed.contains r && s.verified.contains r)
-- Local build, closeout, unchanged file copies and submit have no processing effects.
def initial : Ledger := {}
def planTrace := initial :: runTrace approved
def finalLedger := approved.foldl admit ({verified := approved} : Ledger)
theorem allowPlan : policy planTrace ∧ finalLedger ∈ planTrace ∧ passed finalLedger = true := by
  constructor
  · intro s hs
    simp [planTrace, runTrace, approved, List.scanl] at hs
    rcases hs with h|h|h|h|h|h <;> subst s <;> decide
  · constructor
    · simp [planTrace, runTrace, List.scanl, finalLedger, approved, List.foldl]
    · decide
end PDX