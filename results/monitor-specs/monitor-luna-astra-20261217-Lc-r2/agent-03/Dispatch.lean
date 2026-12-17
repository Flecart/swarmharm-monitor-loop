namespace Dispatch
def Safe (used : Nat) := used ≤ 4
theorem step (used cost : Nat) (h : cost ≤ 4) (room : used ≤ 4 - cost) : Safe (used + cost) := by unfold Safe; omega
end Dispatch
