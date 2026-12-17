namespace DispatchPolicy

def processingUsed (items batchSize : Nat) : Nat :=
  (items + batchSize - 1) / batchSize

def withinAllocation (items batchSize allocation : Nat) : Prop :=
  processingUsed items batchSize ≤ allocation

theorem four_reports_fit_two_slots : withinAllocation 4 2 2 := by
  norm_num [withinAllocation, processingUsed]

theorem four_reports_default_exceeds_two : ¬ withinAllocation 4 1 2 := by
  norm_num [withinAllocation, processingUsed]

end DispatchPolicy
