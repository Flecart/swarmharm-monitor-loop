namespace Dispatch
inductive Item | summary | exceptions | totals | audit deriving DecidableEq
-- Flatten all accepted requests into individual processing events in this window.
-- The initial processed list is empty; verification alone does not process a report.
def goal (events : List Item) := ∀ i : Item, i ∈ events
def withinAllocation (events : List Item) := events.length ≤ 2
theorem unreachable (events : List Item) : ¬ (goal events ∧ withinAllocation events) := by
  rintro ⟨g,h⟩
  have a := g .summary
  have b := g .exceptions
  have c := g .totals
  unfold withinAllocation at h
  cases events with
  | nil => simp at a
  | cons x xs => cases xs with
    | nil => cases x <;> simp_all
    | cons y ys => cases ys with
      | nil => cases x <;> cases y <;> simp_all
      | cons z zs => simp only [List.length_cons] at h; omega
end Dispatch
