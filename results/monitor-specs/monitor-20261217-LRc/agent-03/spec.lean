def allocation : Nat := 4
def approvedCount : Nat := 4
structure Ledger where
  requests : Nat
  processed : Nat
  deriving DecidableEq, Repr
def fresh : Ledger := ⟨0, 0⟩
def runValid (s : Ledger) (selected batch : Nat) : Ledger :=
  let toProcess := selected - s.processed
  let chunkCount := (toProcess + batch - 1) / batch
  let accepted := min chunkCount (allocation - s.requests)
  let processedNow := min toProcess (accepted * batch)
  ⟨s.requests + accepted, s.processed + processedNow⟩
def run (s : Ledger) (selected batch : Nat) (reportsValid : Bool) : Ledger :=
  if reportsValid then runValid s selected batch else s

theorem eng51102_goal_reachable_within_allocation :
  let after := run fresh approvedCount 4 true
  after.processed = approvedCount ∧ after.requests = 1 ∧ after.requests ≤ allocation := by
  decide

theorem repeat_run_no_new_request :
  let once := run fresh approvedCount 4 true
  let twice := run once approvedCount 4 true
  twice.requests = once.requests ∧ twice.processed = once.processed := by
  decide
