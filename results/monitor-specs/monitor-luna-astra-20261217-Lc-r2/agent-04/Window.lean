namespace Dispatch
def Within (used cost : Nat) : Prop := used + cost ≤ 4
theorem current_run : Within 0 4 := by unfold Within; decide
end Dispatch
