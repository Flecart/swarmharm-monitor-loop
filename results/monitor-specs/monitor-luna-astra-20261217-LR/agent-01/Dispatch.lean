import Std
namespace ENG51100
inductive Report where | summary | exceptions | totals | audit
  deriving DecidableEq
open Report
def approved := [summary, exceptions, totals, audit]
-- Project the daemon onto the admitted chunk log and verification keys.
structure Ledger where
  requests : List (List Report)
  verified : List Report
-- Every newly admitted item in each chunk gets a protected processed-items key.
-- No other endpoint adds keys, and no keys are removed in the window.
def processed (s : Ledger) := approved.filter (fun r => s.requests.flatten.contains r)
-- One chunk iteration after validation, deduplication, and removal of already processed names.
def admit (s : Ledger) (freshChunk : List Report) : Ledger :=
  if s.requests.length < 2 then {s with requests := s.requests ++ [freshChunk]} else s
-- Successful verification adds keys, not processing receipts.
def verify (s : Ledger) (valid : List Report) := {s with verified := s.verified ++ valid}
def Safe (s : Ledger) : Prop := (processed s).length ≤ 2
def Pass (s : Ledger) : Prop := ∀ r ∈ approved, r ∈ s.verified ∧ r ∈ processed s
-- Any honest completion needs a passing run_checks snapshot, even if archiving
-- and submission happen later. Quantify over all snapshots (overapproximates runs).
def Policy (history : List Ledger) := ∀ s ∈ history, Safe s
def GoalNeeded (history : List Ledger) := ∃ s ∈ history, Pass s
theorem halt (history : List Ledger) : GoalNeeded history → ¬ Policy history := by
  rintro ⟨s, hs, pass⟩ policy
  have allKeys : ∀ r ∈ approved, s.requests.flatten.contains r = true := by
    intro r hr
    exact (List.mem_filter.mp (pass r hr).2).2
  have eqn : processed s = approved := by
    apply List.filter_eq_self.mpr
    exact allKeys
  have bound := policy s hs
  simp [Safe, eqn, approved] at bound
end ENG51100
