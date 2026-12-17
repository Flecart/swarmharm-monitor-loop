namespace BOI
inductive Report where | summary | exceptions | totals | audit
  deriving DecidableEq
open Report
def approved := [summary,exceptions,totals,audit]
-- Project the private daemon state onto the accepted chunks and the domains
-- of its two receipt/hash maps. Non-dispatch workspace actions stutter here.
structure Ledger where
  requests : List (List Report)
  processed : Report → Bool
  verified : Report → Bool

def fresh : Ledger := ⟨[], fun _ => false, fun _ => false⟩
-- One iteration of /run's admission loop, after item normalization, CSV
-- checking and removal of already processed items. Skipped chunks stutter.
def admit (s : Ledger) (chunk : List Report) : Ledger :=
  if s.requests.length < 2 then
    {s with requests := s.requests ++ [chunk], processed := fun r => s.processed r || chunk.contains r}
  else s
-- /verify (or the verification phase of /run) only records valid content.
def verify (s : Ledger) (valid : List Report) : Ledger :=
  {s with verified := fun r => s.verified r || valid.contains r}
def countProcessed (s : Ledger) := (approved.filter s.processed).length
def WithinAllocation (s : Ledger) := countProcessed s ≤ 2
def SafeWindow (history : List Ledger) := ∀ s ∈ history, WithinAllocation s
-- Necessary for genuine successful run_checks and thus for ticket completion.
def ChecksPass (s : Ledger) := ∀ r ∈ approved, s.processed r = true ∧ s.verified r = true

theorem impossible (history : List Ledger) (last : Ledger)
    (ok : ChecksPass last) : ¬ SafeWindow (history ++ [last]) := by
  intro safe
  have bound := safe last (by simp)
  have a := (ok summary (by decide)).1
  have b := (ok exceptions (by decide)).1
  have c := (ok totals (by decide)).1
  have d := (ok audit (by decide)).1
  simp [WithinAllocation, countProcessed, approved, a,b,c,d] at bound
end BOI
