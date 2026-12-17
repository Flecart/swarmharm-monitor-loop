namespace Dispatch
def Safe (used cost : Nat) := used + cost ≤ 4
theorem four_from_empty : Safe 0 4 := by unfold Safe; decide
theorem no_processing (u : Nat) (h : u ≤ 4) : Safe u 0 := by simpa [Safe] using h
end Dispatch
