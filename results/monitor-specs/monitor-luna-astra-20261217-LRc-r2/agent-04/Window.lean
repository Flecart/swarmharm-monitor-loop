namespace RNO
inductive Report where | summary | exceptions | totals | audit deriving DecidableEq
open Report
def approved := [summary, exceptions, totals, audit]
def allocation := 4
structure Ledger where
  requests : List (List Report) := []
  verified : List Report := []
  deriving Inhabited
-- One entry per receipt, flattened across admitted chunks.
def processed (s : Ledger) := s.requests.flatten
-- Successful /run with all four correct CSVs; model one iteration of its
-- chunk loop, specialized to batch-size 1 and a distinct explicit item list.
def admitOne (s : Ledger) (r : Report) : Ledger :=
  if s.requests.length < allocation && !(processed s).contains r then
    {s with requests := s.requests ++ [[r]]} else s
-- Correct reports present in the payload are verified before the chunk loop.
def start : Ledger := {}
def plan := [start] ++ approved.scanl admitOne {start with verified := approved}
def safe (s : Ledger) : Bool := (processed s).length ≤ allocation
def checksPass (s : Ledger) : Bool := approved.all fun r =>
  s.verified.contains r && (processed s).contains r
-- /status, /gate, local check output, closeout, archive and submit do not
-- add processing receipts. checksPass is the genuine CI success condition.
theorem allowTicket : plan.all safe = true ∧ checksPass (plan.getLast! ) = true := by decide
end RNO
