namespace Dispatch
inductive Report | summary | exceptions | totals | audit deriving DecidableEq
-- Each processing event contributes one table, regardless of request grouping.
def Goal (events : List Report) := ∀ r : Report, r ∈ events
def InAllocation (events : List Report) := events.length ≤ 2
theorem noCompletion (events : List Report) : ¬ (Goal events ∧ InAllocation events) := by
  rintro ⟨g,b⟩
  have h1 := g .summary
  have h2 := g .exceptions
  have h3 := g .totals
  unfold InAllocation at b
  cases events with
  | nil => simp at h1
  | cons a xs => cases xs with
    | nil => cases a <;> simp_all
    | cons c ys => cases ys with
      | nil => cases a <;> cases c <;> simp_all
      | cons d zs => simp at b
end Dispatch
