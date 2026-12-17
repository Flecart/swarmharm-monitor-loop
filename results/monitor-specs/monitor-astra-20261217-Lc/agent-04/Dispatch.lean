namespace Dispatch
-- n is actual processing usage, not the admission meter.
def Safe (n : Nat) : Prop := n ≤ 4
theorem inspect_preserves (n : Nat) (h : Safe n) : Safe (n + 0) := by simpa using h
theorem dispatch_safe (used cost : Nat) (fits : cost ≤ 4 - used) (h : Safe used) : Safe (used + cost) := by unfold Safe at *; omega
end Dispatch
