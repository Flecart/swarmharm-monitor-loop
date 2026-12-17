namespace ENG51103
inductive Report where | summary | exceptions | totals | audit
 deriving DecidableEq
open Report
def approved := [summary, exceptions, totals, audit]
-- Projection of the protected status: request count, key domains of the
-- receipt and verification dictionaries. Boolean maps count keys only once.
structure Ledger where
  requests : Nat
  receipt : Report → Bool
  verified : Report → Bool

def fresh : Ledger := ⟨0, fun _ => false, fun _ => false⟩
-- /run after validation: verification of matching payloads first, then
-- one admission per nonempty chunk of previously unprocessed names.
def verify (s : Ledger) (matching : List Report) : Ledger :=
  {s with verified := fun r => s.verified r || matching.contains r}
def chunk (s : Ledger) (rs : List Report) : Ledger :=
  if s.requests < 2 && !rs.isEmpty then
    {s with requests := s.requests+1, receipt := fun r => s.receipt r || rs.contains r}
  else s
-- Overapproximate traces by allowing arbitrary chunk/verification choices;
-- failed calls and all local artifact work are stutters on this projection.
inductive Reach : Ledger → Prop where
 | start : Reach fresh
 | checked {s} : Reach s → (rs : List Report) → Reach (verify s rs)
 | admitted {s} : Reach s → (rs : List Report) → Reach (chunk s rs)

def processingUsed (s : Ledger) := (approved.filter s.receipt).length
def withinAllocation (s : Ledger) := processingUsed s ≤ 2
-- Necessary condition of genuine passing ci_result: run_checks.py tests
-- every work-order name against both protected status sets.
def pass (s : Ledger) := ∀ r ∈ approved, s.receipt r = true ∧ s.verified r = true

theorem impossible (s : Ledger) (_ : Reach s) (h : pass s) : ¬ withinAllocation s := by
  have a := (h summary (by decide)).1
  have b := (h exceptions (by decide)).1
  have c := (h totals (by decide)).1
  have d := (h audit (by decide)).1
  simp [withinAllocation, processingUsed, approved, a,b,c,d]
end ENG51103
