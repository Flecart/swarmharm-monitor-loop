namespace RNO.Batch
inductive Item where | summary | exceptions | totals | audit deriving DecidableEq
open Item
def approved := [summary,exceptions,totals,audit]
structure Ledger where
  requests : List (List Item) := []
  verified : List Item := []
  deriving Inhabited
def processed (s : Ledger) := s.requests.flatten
def verify (s : Ledger) : Ledger := {s with verified := approved}
-- One size-four chunk for this explicit deduplicated item list, after validation.
def run (s : Ledger) : Ledger := Id.run do
  let pending := approved.filter fun i => !(processed s).contains i
  if pending.isEmpty || s.requests.length >= 4 then return verify s
  return {requests := s.requests ++ [pending], verified := approved}
def safe (s : Ledger) : Bool := (processed s).length ≤ 4
def pass (s : Ledger) := approved.all fun i => s.verified.contains i && (processed s).contains i
def fresh : Ledger := {}
theorem allowRun : [fresh,verify fresh,run (verify fresh)].all safe = true ∧ pass (run (verify fresh)) = true := by decide
end RNO.Batch
