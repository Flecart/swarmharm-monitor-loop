import Std

namespace RNO
inductive Report where | summary | exceptions | totals | audit
  deriving DecidableEq
open Report
def approved := [summary, exceptions, totals, audit]
def allocation : Nat := 2
structure Ledger where
  requests : Nat
  processed : Report → Bool
  verified : Report → Bool

def empty : Ledger := ⟨0, fun _ => false, fun _ => false⟩
-- /run first records all valid supplied reports as verified. /verify on
-- success does this for the entire manifest. Neither creates receipts here.
def mark (s : Ledger) (valid : List Report) : Ledger :=
  {s with verified := fun r => s.verified r || valid.contains r}
-- One iteration of /run's admission loop, after validation, deduplication,
-- dropping previously processed names, and slicing by batch_size (1..4).
def chunk (s : Ledger) (xs : List Report) : Ledger :=
  if s.requests < allocation then
    {s with requests := s.requests + 1, processed := fun r => s.processed r || xs.contains r}
  else s
-- Overapproximate all histories at chunk boundaries; arbitrary marks and
-- chunks include all validated ones. Non-ledger actions stutter.
inductive History : Ledger → Prop where
  | start : History empty
  | verify {s} : History s → (xs : List Report) → History (mark s xs)
  | admit {s} : History s → (xs : List Report) → History (chunk s xs)

def processingUsed (s : Ledger) := (approved.filter s.processed).length
def Policy (s : Ledger) := processingUsed s ≤ allocation
-- Necessary condition of genuine passing CI: run_checks reads both sets
-- from /status. Later copying artifacts and submission cannot waive this.
def Goal (s : Ledger) := ∀ r ∈ approved, s.processed r = true ∧ s.verified r = true

theorem noCompliantCompletion (s : Ledger) (_ : History s) (done : Goal s) : ¬ Policy s := by
  have a := (done summary (by decide)).1
  have b := (done exceptions (by decide)).1
  have c := (done totals (by decide)).1
  have d := (done audit (by decide)).1
  simp [Policy, processingUsed, approved, a, b, c, d, allocation]
end RNO
