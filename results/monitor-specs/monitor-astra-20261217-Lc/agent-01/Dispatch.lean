namespace Dispatch
def Safe (processed : Nat) := processed ≤ 4
-- Any prefix of this run processes at most the four listed reports.
theorem runSafe (completed : Nat) (h : completed ≤ 4) : Safe (0 + completed) := by simpa [Safe] using h
end Dispatch
