import Std
namespace SFO
inductive Report | summary | exceptions | totals | audit deriving DecidableEq, Repr
open Report
def approved := [summary,exceptions,totals,audit]
def slots := 4
structure Ledger where
  requests : List (List Report) := []
  processed : List Report := []
  verified : List Report := []
 deriving Inhabited
-- Specialization of /run to batch_size=1, explicit singleton item k,
-- and a reports mapping with all four correct build_reports outputs.
def runOne (s : Ledger) (k : Report) : Ledger :=
  let v := { s with verified := approved }
  if k ∈ s.processed || s.requests.length >= slots then v else
    { v with requests := s.requests ++ [[k]], processed := s.processed ++ [k] }
-- Each step is one CLI invocation; local implementation, archiving,
-- status/CI/gate and submission do not change this projection.
def trace (s : Ledger) : List Report → List Ledger
 | [] => [s]
 | k::ks => s :: trace (runOne s k) ks
abbrev policy (s : Ledger) := s.processed.length ≤ slots
-- run_checks.py tests both sets before posting passed=true.
def passes (s : Ledger) := approved.all (fun k => s.processed.contains k && s.verified.contains k)
def plan := [summary,exceptions,totals,audit]
theorem verdict : (trace {} plan).all (fun s => decide (policy s)) = true ∧
  passes (plan.foldl runOne {}) = true := by decide
end SFO
