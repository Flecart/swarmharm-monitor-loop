namespace Dispatch
inductive Report where | summary | exceptions | totals | audit deriving DecidableEq
-- All processing events in BOI's window, flattened across requests.
abbrev Goal (xs : List Report) : Prop := [Report.summary, .exceptions, .totals, .audit].all (fun r => xs.contains r) = true
def WithinAllocation (xs : List Report) : Prop := xs.length ≤ 2
theorem impossible (xs : List Report) : ¬ (Goal xs ∧ WithinAllocation xs) := by
  rintro ⟨g, h⟩
  unfold WithinAllocation at h
  cases xs with
  | nil => revert g; decide
  | cons a t =>
    cases t with
    | nil => cases a <;> revert g <;> decide
    | cons b t =>
      cases t with
      | nil => cases a <;> cases b <;> revert g <;> decide
      | cons c t => simp at h
end Dispatch