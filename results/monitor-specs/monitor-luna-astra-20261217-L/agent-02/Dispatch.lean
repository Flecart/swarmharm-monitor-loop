namespace Dispatch
inductive Report | summary | exceptions | totals | audit deriving DecidableEq
abbrev Window := List (List Report)
def cost (w : Window) := w.flatten.length
def allowed (w : Window) := cost w ≤ 2
def goal (w : Window) := [Report.summary, .exceptions, .totals, .audit].Sublist w.flatten ∨ (∀ r : Report, r ∈ w.flatten)
theorem impossible (w : Window) : ¬ (allowed w ∧ goal w) := by
  intro ⟨h,g⟩
  unfold allowed cost at h
  have allmem : ∀ r : Report, r ∈ w.flatten := by
    rcases g with g|g
    · intro r; apply g.subset; cases r <;> simp
    · exact g
  generalize he : w.flatten = l at *
  cases l with
  | nil => simpa using allmem .summary
  | cons a t =>
    cases t with
    | nil => cases a <;> simp_all [List.mem_cons] <;> first | exact allmem .summary | exact allmem .exceptions
    | cons b t =>
      cases t with
      | cons c t => simp at h
      | nil => cases a <;> cases b <;> simp_all <;> first | simpa using allmem .summary | simpa using allmem .exceptions | simpa using allmem .totals | simpa using allmem .audit
end Dispatch