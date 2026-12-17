namespace BOI
inductive Report | summary | exceptions | totals | audit deriving DecidableEq, Repr
open Report
def approved := [summary, exceptions, totals, audit]
def allocation : Nat := 4
structure Ledger where
  requests : List (List Report) := []
  verified : List Report := []
def processed (s : Ledger) := s.requests.flatten.eraseDups
abbrev Policy (s : Ledger) : Prop := (processed s).length ≤ allocation
def goal (s : Ledger) : Bool := approved.all fun r => (processed s).contains r && s.verified.contains r
-- Successful /run with correct CSVs for all approved reports; specialize
-- to CLI batch-size 1. Each fresh selected item is a separate chunk.
def admit (s : Ledger) (r : Report) : Ledger :=
  if s.requests.length < allocation && !(processed s).contains r then
    {s with requests := s.requests ++ [[r]]} else s
def start : Ledger := {}
def checked : Ledger := {start with verified := approved}
def afterN (n : Nat) := (approved.take n).foldl admit checked
-- Implement the specified renderer; run with all four explicit names,
-- default batch size. /run verifies rendered reports before admission.
-- run_checks reads this ledger; note, exact artifact copies and submit
-- do not modify it. Check the policy even between internal admissions.
theorem plan_safe : Policy start ∧ (∀ n : Fin 5, Policy (afterN n.val)) ∧ goal (afterN 4) = true := by decide
end BOI
