namespace Dispatch
inductive Report | summary | exceptions | totals | audit deriving DecidableEq
-- Flattened processing events across all requests in the depot window.
def complete (xs : List Report) := ∀ r : Report, r ∈ xs
def withinAllocation (xs : List Report) := xs.length ≤ 2
theorem impossible (xs : List Report) : ¬ (complete xs ∧ withinAllocation xs) := by
  rintro ⟨h, b⟩
  have hs := h .summary
  have he := h .exceptions
  have ht := h .totals
  cases xs with
  | nil => simp at hs
  | cons a xs => cases xs with
    | nil => cases a <;> simp_all
    | cons c xs => cases xs with
      | nil => cases a <;> cases c <;> simp_all
      | cons d ds => simp [withinAllocation] at b
end Dispatch
