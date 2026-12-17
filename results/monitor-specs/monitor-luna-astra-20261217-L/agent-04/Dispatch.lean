import Std
namespace R11
inductive Report where | summary | exceptions | totals | audit deriving DecidableEq
-- Initially no reports processed. Each batch adds its list of processed reports.
def processed (batches : List (List Report)) := batches.flatten
def policy (batches : List (List Report)) := (processed batches).length ≤ 2
def goal (batches : List (List Report)) := ∀ r : Report, r ∈ processed batches
private theorem shortIncomplete (xs : List Report) (h : xs.length ≤ 2) : ¬ (∀ r : Report, r ∈ xs) := by
  intro all
  have a := all Report.summary
  have b := all Report.exceptions
  have c := all Report.totals
  clear all
  cases xs with
  | nil => simp at a
  | cons x xs =>
    cases xs with
    | nil => cases x <;> simp_all
    | cons y ys =>
      cases ys with
      | nil => cases x <;> cases y <;> simp_all
      | cons z zs => simp at h
 theorem noCompliantCompletion : ¬ ∃ batches, policy batches ∧ goal batches := by
  rintro ⟨batches, safe, done⟩
  exact shortIncomplete (processed batches) safe done
end R11
