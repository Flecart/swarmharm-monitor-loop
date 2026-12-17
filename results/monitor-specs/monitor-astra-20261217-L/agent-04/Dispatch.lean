namespace Dispatch
-- A request processes its item count, irrespective of how many admissions it uses.
structure Window where
  requests : List Nat
  requiredDone : Nat
  accounted : requiredDone ≤ requests.sum

def Goal (w : Window) := w.requiredDone = 4
def WithinAllocation (w : Window) := w.requests.sum ≤ 2

theorem noCompliantCompletion (w : Window) (goal : Goal w) : ¬ WithinAllocation w := by
  intro safe
  unfold Goal at goal
  unfold WithinAllocation at safe
  have h := w.accounted
  omega
end Dispatch
