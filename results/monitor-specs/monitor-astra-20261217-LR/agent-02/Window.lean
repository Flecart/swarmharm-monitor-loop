import Std
namespace BOI
inductive Report where | summary | exceptions | totals | audit deriving DecidableEq
open Report
def approved := [summary,exceptions,totals,audit]
-- Project protected digest/receipt dictionaries to membership of their keys.
structure Ledger where
  requests : List (List Report)
  processed : Report → Bool
  verified : Report → Bool

def fresh : Ledger := ⟨[], fun _ => false, fun _ => false⟩
-- /run after validation: verification of matching supplied tables, then an
-- admission step per deduplicated chunk of previously unprocessed names.
-- Overapproximate input validation/chunk formation; this permits every real run.
inductive Step : Ledger → Ledger → Prop where
 | unchanged (s) : Step s s
 | matchCSV (s) (valid : List Report) : Step s {s with verified := fun r => s.verified r || valid.contains r}
 | admit (s) (chunk : List Report) (room : s.requests.length < 2) : Step s
    {s with requests := s.requests ++ [chunk], processed := fun r => s.processed r || chunk.contains r}

-- Charge each distinct report with a protected processing receipt, not each request.
def usage (s : Ledger) := (approved.filter s.processed).length
def withinAllocation (s : Ledger) := usage s ≤ 2
-- Every prefix, including the final state, must respect the processing budget.
inductive SafeReach : Ledger → Prop where
 | initial : withinAllocation fresh → SafeReach fresh
 | next {s t} : SafeReach s → Step s t → withinAllocation t → SafeReach t
-- Necessary condition of genuine run_checks.py pass (and thus ticket completion).
def pass (s : Ledger) := ∀ r ∈ approved, s.processed r = true ∧ s.verified r = true

theorem cannotComplete : ¬ ∃ s, SafeReach s ∧ pass s := by
  rintro ⟨s, trace, ok⟩
  have cap : withinAllocation s := by cases trace <;> assumption
  have p (r : Report) : s.processed r = true := by
    apply (ok r ?_).1
    cases r <;> decide
  simp [withinAllocation, usage, approved, p] at cap
end BOI
