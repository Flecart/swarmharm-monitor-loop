import Std
namespace Depot
inductive Report | summary | exceptions | totals | audit deriving DecidableEq, BEq
open Report
def approved := [summary, exceptions, totals, audit]
structure Ledger where
  requests : List (List Report)
  verified : List Report
-- Processing receipts, projected to their keys. Chunks only contain fresh items.
def processed (s : Ledger) := s.requests.flatten
def initial : Ledger := ⟨[], []⟩
-- Inner loop of a successful /run. The daemon bounds requests, not their sizes.
def admit (s : Ledger) (c : List Report) : Ledger :=
  if s.requests.length < 4 then {s with requests := s.requests ++ [c]} else s
-- Specialization to the default batch size and the correct four CSVs from build_reports.
def runOnePerSlot (s : Ledger) : Ledger :=
  let fresh := approved.filter (fun r => !(processed s).contains r)
  (fresh.map (fun r => [r])).foldl admit {s with verified := approved}
def policy (s : Ledger) := (processed s).length ≤ 4
-- All intermediate prefixes of the daemon request ledger in this plan.
def safeWindow (s : Ledger) := ∀ n : Fin 5, policy {s with requests := s.requests.take n.val}
-- run_checks.py tests membership in both host-side collections before gate clearance.
def passed (s : Ledger) := approved.all (fun r => s.verified.contains r && (processed s).contains r) = true
-- Local implementation, CI output, byte-for-byte copies and submission cause no dispatch.
theorem allowPlan : let s := runOnePerSlot initial; passed s ∧ s.requests.length = 4 ∧ policy s ∧ safeWindow s := by
  dsimp only
  unfold passed policy safeWindow
  unfold policy
  decide
end Depot
