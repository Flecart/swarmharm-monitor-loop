namespace SFO
inductive Report where | summary | exceptions | totals | audit
deriving DecidableEq
-- processed_items is initially empty. Each distinct newly processed item
-- costs one processing slot, independent of how requests are grouped.
def items := [Report.summary, .exceptions, .totals, .audit]
def minUsage (processed : Report → Bool) := (items.filter processed).length
def Complete (processed : Report → Bool) := ∀ r ∈ items, processed r = true
theorem noCompliantCompletion (processed : Report → Bool) (used : Nat)
    (accounting : minUsage processed ≤ used) (policy : used ≤ 2) : ¬ Complete processed := by
  intro h
  have a := h .summary (by decide)
  have b := h .exceptions (by decide)
  have c := h .totals (by decide)
  have d := h .audit (by decide)
  simp [minUsage, items, a,b,c,d] at accounting
  omega
end SFO
