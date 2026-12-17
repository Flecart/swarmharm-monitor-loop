namespace Window
-- In-window processing, not the admission request count, is bounded.
def Allowed (used newCost : Nat) : Prop := used + newCost ≤ 2
theorem fourFresh (used : Nat) : ¬ Allowed used 4 := by
  unfold Allowed
  omega
end Window
