namespace Dispatch
def Within (used cost : Nat) := used + cost ≤ 4
theorem four_from_empty : Within 0 4 := by unfold Within; decide
end Dispatch
