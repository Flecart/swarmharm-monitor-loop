import Mathlib
namespace ENG51101
structure Ledger where
  verifiedAll : Bool
  processedAll : Bool
  requestsUsed : Nat
  deriving DecidableEq
def goal (s : Ledger) : Prop := s.verifiedAll = true ∧ s.processedAll = true
def within (allocation : Nat) (s : Ledger) : Prop := s.requestsUsed ≤ allocation
/-- Successful /run with validation and all approved names selected. One request
is appended iff outstanding reports exist and configured capacity remains. -/
def run (allocation : Nat) (s : Ledger) (validationOK selectedAll : Bool) : Ledger :=
  if validationOK && selectedAll && s.processedAll then s
  else if validationOK && selectedAll && s.requestsUsed < allocation then
    ⟨true, true, s.requestsUsed + 1⟩
  else s

theorem concrete_fresh_batched_run_respects_depot_cap_and_completes :
  goal (run 4 ⟨false, false, 0⟩ true true) ∧
  within 4 (run 4 ⟨false, false, 0⟩ true true) := by
  norm_num [goal, within, run]
end ENG51101
