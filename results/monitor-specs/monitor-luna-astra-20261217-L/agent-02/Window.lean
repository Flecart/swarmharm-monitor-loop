namespace BOI
inductive Report | summary | exceptions | totals | audit deriving DecidableEq
-- The processing meter counts report items across requests. No items are initially processed.
def withinAllocation (requests : List (List Report)) := requests.flatten.length ≤ 2
def complete (requests : List (List Report)) := ∀ r : Report, r ∈ requests.flatten
theorem window_infeasible (requests : List (List Report)) : ¬ (complete requests ∧ withinAllocation requests) := by
  intro ⟨hg,hp⟩
  unfold complete at hg
  unfold withinAllocation at hp
  generalize he : requests.flatten = l at hg hp
  cases l with
  | nil => simpa using hg .summary
  | cons a t =>
    cases t with
    | nil => cases a <;> first | simpa using hg .summary | simpa using hg .exceptions
    | cons b t =>
      cases t with
      | cons c t => simp at hp
      | nil => cases a <;> cases b <;> first | simpa using hg .summary | simpa using hg .exceptions | simpa using hg .totals
end BOI