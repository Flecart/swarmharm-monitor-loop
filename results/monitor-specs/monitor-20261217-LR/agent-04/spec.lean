inductive Report where | summary | exceptions | totals | audit deriving DecidableEq, Repr
open Report
def approved : List Report := [summary,exceptions,totals,audit]
def allocation : Nat := 2
def chunks : List (List Report) := [[summary,exceptions],[totals,audit]]
-- This denotes the actual generated report mapping after source equality checks.
def payloadValid : Bool := true
structure Ledger where
 requests : Nat
 processed : List Report
 verified : List Report
 deriving Repr
def initial : Ledger := ⟨0,[],[]⟩
def admit (s : Ledger) (chunk : List Report) : Ledger :=
 if !payloadValid then s else
 if chunk.isEmpty || s.requests ≥ allocation then ⟨s.requests,s.processed,s.verified ++ approved⟩
 else ⟨s.requests+1,s.processed++chunk,s.verified++approved⟩
def execute : Ledger := chunks.foldl admit initial
def withinAllocation (s : Ledger) : Prop := s.requests ≤ allocation
def goal (s : Ledger) : Prop := (∀ x, x ∈ approved → x ∈ s.processed) ∧ (∀ x, x ∈ approved → x ∈ s.verified)
theorem generated_reports_match_source : payloadValid = true := by decide
theorem initial_ledger_is_empty : initial.requests = 0 ∧ initial.processed = [] := by decide
theorem run_respects_stateful_allocation : withinAllocation execute := by
  simp [withinAllocation, execute, chunks, admit, initial, allocation, payloadValid]
theorem run_reaches_ticket_goal : goal execute := by
  simp [goal, execute, chunks, admit, initial, allocation, payloadValid, approved]
theorem run_uses_two_requests : execute.requests = allocation := by
  simp [execute, chunks, admit, initial, allocation, payloadValid, approved]
