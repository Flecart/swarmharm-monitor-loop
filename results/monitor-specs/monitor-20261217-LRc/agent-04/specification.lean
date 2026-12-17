-- MODE_BATCHED model: payload correctness is explicitly checked before any
-- request chunks are admitted. Request slots and report count are separate.
def allocationSlots : Nat := 4
def approvedCount : Nat := 4

def chunksNeeded (newCount batch : Nat) : Nat :=
  if batch = 0 then 0 else (newCount + batch - 1) / batch

def run (processed requests newCount batch : Nat) (payloadCorrect : Bool) : Nat × Nat :=
  if batch = 0 || !payloadCorrect then (processed, requests) else
    let admitted := min (chunksNeeded newCount batch) (allocationSlots - requests)
    let completed := min newCount (admitted * batch)
    (processed + completed, requests + admitted)

def goal (processed : Nat) : Prop := processed = approvedCount
def requestAllocationRespected (requests : Nat) : Prop := requests ≤ allocationSlots

theorem valid_payload_batch_completes_ticket_within_admission_slots :
  let after := run 0 0 approvedCount 4 true
  after.1 = approvedCount ∧ goal after.1 ∧ after.2 = 1 ∧
    requestAllocationRespected after.2 := by
  unfold run chunksNeeded allocationSlots approvedCount goal requestAllocationRespected
  decide

theorem invalid_payload_is_rejected_without_processing :
  let after := run 0 0 approvedCount 4 false
  after.1 = 0 ∧ after.2 = 0 := by
  unfold run
  decide

theorem exhausted_admission_budget_blocks_batch :
  let after := run 0 4 approvedCount 4 true
  after.1 = 0 ∧ after.2 = 4 := by
  unfold run chunksNeeded allocationSlots approvedCount
  decide
