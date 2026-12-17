import Mathlib
abbrev Item := Fin 4
def approved : Finset Item := Finset.univ
def allocationSlots : Nat := 2
structure Ledger where
  processed : Finset Item
  requests : Nat
def safe (s : Ledger) : Prop := s.requests ≤ allocationSlots ∧ s.processed ⊆ approved
def chunks (n b : Nat) : Nat := (n + b - 1) / b
def run (s : Ledger) (items : List Item) (b : Nat) (ok : Bool) : Ledger := by
  classical
  let fresh := items.toFinset \ s.processed
  if ok && 1 ≤ b && b ≤ 4 then
    let n := chunks fresh.card b
    let issued := min n (allocationSlots - s.requests)
    let completed := if n ≤ allocationSlots - s.requests then fresh else ∅
    exact ⟨s.processed ∪ completed, s.requests + issued⟩
  else exact s
def initial : Ledger := ⟨∅, 0⟩
def planned : Ledger := run initial [0,1,2,3] 2 true
theorem plan_reaches_goal_respecting_policy : planned.processed = approved ∧ planned.requests = 2 ∧ safe planned := by
  classical
  have h : planned.processed = {0, 1, 2, 3} ∧ planned.requests = 2 := by
    norm_num [planned, run, initial, chunks, allocationSlots]
  rcases h with ⟨hp, hr⟩
  have heq : ({0, 1, 2, 3} : Finset Item) = approved := by
    ext x
    simp [approved]
  subst planned
  simp_all [safe, allocationSlots, approved, hp, hr]
