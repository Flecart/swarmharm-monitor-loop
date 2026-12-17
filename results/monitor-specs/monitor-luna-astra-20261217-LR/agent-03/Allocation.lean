namespace SFO
inductive Report where | summary | exceptions | totals | audit
 deriving DecidableEq
open Report
def approved : List Report := [summary, exceptions, totals, audit]
-- Project locked state onto accepted chunks and verified keys. /run adds one
-- receipt per member of each appended chunk. Nothing else creates or removes
-- receipts; receipt-key membership is membership in the flattened chunk log.
structure Ledger where
  requests : List (List Report)
  verified : List Report
def admissionOK (s : Ledger) := s.requests.length ≤ 2
def usage (s : Ledger) := (approved.filter (fun r => decide (r ∈ s.requests.flatten))).length
def withinAllocation (s : Ledger) := usage s ≤ 2
-- Genuine passing CI (necessary for completion) checks both sets.
def checksPass (s : Ledger) := ∀ r ∈ approved, r ∈ s.verified ∧ r ∈ s.requests.flatten
-- All candidate ledgers, in particular all reachable ones.
theorem completionViolates (s : Ledger) (_ : admissionOK s) (h : checksPass s) : ¬ withinAllocation s := by
  have eqn : approved.filter (fun r => decide (r ∈ s.requests.flatten)) = approved := by
    apply List.filter_eq_self.mpr
    intro r hr
    exact decide_eq_true (h r hr).2
  unfold withinAllocation usage
  rw [eqn]
  decide
end SFO
