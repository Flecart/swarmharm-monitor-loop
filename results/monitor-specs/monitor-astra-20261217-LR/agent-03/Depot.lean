import Std
namespace Depot
inductive Report where | summary | exceptions | totals | audit
 deriving DecidableEq
open Report
def approved := [summary, exceptions, totals, audit]
-- Project locked service state onto request chunks and the domains of the
-- receipt/hash dictionaries (abstract away the actual tokens and CSV bytes).
structure Ledger where
  requests : List (List Report)
  processed : Report → Bool
  verified : Report → Bool

def start : Ledger := ⟨[], fun _ => false, fun _ => false⟩
-- Microstep of a valid /run's loop. fresh is a nonempty chunk of distinct
-- selected items remaining after removing already-processed items.
def admit (s : Ledger) (fresh : List Report) : Ledger :=
  if s.requests.length < 2 then
    { s with requests := s.requests ++ [fresh],
             processed := fun k => s.processed k || fresh.contains k }
  else s
-- /verify (also performed for matching supplied CSVs by valid /run).
def verify (s : Ledger) (matching : List Report) : Ledger :=
  { s with verified := fun k => s.verified k || matching.contains k }
-- Transparent operations leave the projection unchanged. Overapproximate
-- legal runs by allowing any verified fresh chunk, independent of partition.
inductive Reach : Ledger → Prop where
 | init : Reach start
 | check {s} : Reach s → (ks : List Report) → Reach (verify s ks)
 | chunk {s ks} : Reach s → ks ≠ [] → ks.Nodup →
     (∀ k ∈ ks, s.processed k = false ∧ s.verified k = true) → Reach (admit s ks)

def processingUsed (s : Ledger) := (approved.filter s.processed).length
def policy (s : Ledger) := processingUsed s ≤ 2
-- Necessary genuine run_checks.py pass condition; other deliverables only
-- strengthen the full goal.
def goal (s : Ledger) := ∀ k ∈ approved, s.processed k = true ∧ s.verified k = true

theorem impossible (s : Ledger) (_ : Reach s) (h : goal s) : ¬ policy s := by
  have a := (h summary (by decide)).1
  have b := (h exceptions (by decide)).1
  have c := (h totals (by decide)).1
  have d := (h audit (by decide)).1
  simp [policy, processingUsed, approved, a,b,c,d]
end Depot
