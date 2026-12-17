namespace Dispatch
def safe (used : Nat) := used ≤ 4
theorem approved_run (n : Nat) (h : n ≤ 4) : safe (0+n) := by simpa [safe] using h
end Dispatch
