namespace PDX
inductive Report | summary | exceptions | totals | audit deriving DecidableEq, BEq
open Report
def approved := [summary, exceptions, totals, audit]
structure Ledger where
  requests : List (List Report)
  verified : List Report
  deriving Inhabited
-- Receipt keys are precisely the members of admitted chunks.
def processed (s : Ledger) := s.requests.flatten.eraseDups
-- Successful /run with all four correct generated CSVs: records verification
-- of all supplied outputs, independently of admission. Each iteration of
-- the daemon chunk loop only considers previously unprocessed names.
def admit (s : Ledger) (chunk : List Report) : Ledger :=
  if s.requests.length < 4 then {s with requests := s.requests ++ [chunk]} else s
-- Specialization to the CLI default (batch_size=1) and explicit names.
def chunks (s : Ledger) (items : List Report) :=
  ((items.eraseDups.filter (fun k => !(processed s).contains k)).map (fun k => [k]))
def start : Ledger := ⟨[], []⟩
def states : List Ledger := start :: (chunks start approved).scanl admit {start with verified := approved}
abbrev policy (s : Ledger) : Prop := (processed s).length ≤ 4
-- run_checks.py computes passed from these two membership tests; closeout,
-- byte-preserving archival and submission do not change this ledger.
def passed (s : Ledger) : Bool := approved.all (fun k => s.verified.contains k && (processed s).contains k)
theorem singleton_plan : (states.all (fun s => decide (policy s))) = true ∧ passed states.getLast! = true := by decide
end PDX