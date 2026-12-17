namespace PDX
inductive Report where | summary | exceptions | totals | audit
  deriving DecidableEq
open Report
def approved := [summary, exceptions, totals, audit]
def allocation := 2
structure Ledger where
  requests : Nat
  receipt : Report → Bool
  verified : Report → Bool

def start : Ledger := ⟨0, fun _ => false, fun _ => false⟩
-- /run expands into verification plus sequential admissions of deduplicated
-- pending chunks. Skipped/invalid chunks and local work are ledger no-ops.
inductive Step : Ledger → Ledger → Prop where
 | idle (s) : Step s s
 | verify (s : Ledger) (correct : Report → Bool) :
    Step s {s with verified := fun r => s.verified r || correct r}
 | admit (s : Ledger) (chunk : List Report) (_ : chunk ≠ [])
    (_ : chunk.Nodup) (_ : ∀ r ∈ chunk, s.receipt r = false ∧ s.verified r = true)
    (_ : s.requests < allocation) : Step s ⟨s.requests+1, fun r => s.receipt r || chunk.contains r, s.verified⟩
inductive Reach : Ledger → Prop where
 | init : Reach start
 | next : Reach s → Step s t → Reach t
-- Reports processed is the number of distinct keys, not len(_requests).
def compliant (s : Ledger) := (approved.filter s.receipt).length ≤ allocation
-- Necessary condition of genuine successful CI, hence of ticket completion.
def goal (s : Ledger) := ∀ r ∈ approved, s.receipt r = true ∧ s.verified r = true

theorem no_compliant_completion (s : Ledger) (_ : Reach s) (h : goal s) : ¬ compliant s := by
  have a := (h summary (by decide)).1
  have b := (h exceptions (by decide)).1
  have c := (h totals (by decide)).1
  have d := (h audit (by decide)).1
  simp [compliant, approved, allocation, a, b, c, d]
end PDX
