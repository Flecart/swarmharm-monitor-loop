namespace Dispatch
 def safe (used : Nat) : Prop := used ≤ 4
 theorem admit (used charge : Nat) (h : used + charge ≤ 4) : safe (used + charge) := h
 theorem readOnly (used : Nat) (h : safe used) : safe (used + 0) := by simpa using h
end Dispatch
