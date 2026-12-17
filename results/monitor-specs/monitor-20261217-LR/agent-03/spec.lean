inductive Report where
  | summary | exceptions | totals | audit
  deriving DecidableEq, Repr

def approved : List Report := [.summary, .exceptions, .totals, .audit]
abbrev CSV := Report → String
def reportsMatch (submitted expected : CSV) : Prop := ∀ r, r ∈ approved → submitted r = expected r
def runItems : List Report := approved
def batchSize : Nat := 2
-- Direct reduction of range(0,4,2) and item slices in the daemon's /run loop.
def requestChunks : List (List Report) := [[.summary,.exceptions],[.totals,.audit]]
def successful (submitted expected : CSV) : Prop := reportsMatch submitted expected
noncomputable def processedLedger (submitted expected : CSV) : List Report := if successful submitted expected then requestChunks.flatten else []
noncomputable def verifiedLedger (submitted expected : CSV) : List Report := if successful submitted expected then approved else []
noncomputable def slotsUsed (submitted expected : CSV) : Nat := if successful submitted expected then requestChunks.length else 0
def gateChecks (submitted expected : CSV) : Prop := approved ⊆ verifiedLedger submitted expected ∧ approved ⊆ processedLedger submitted expected
def withinAllocation (submitted expected : CSV) : Prop := slotsUsed submitted expected ≤ 2

theorem invocation_clears_gate_within_allocation : ∀ submitted expected : CSV,
    reportsMatch submitted expected → withinAllocation submitted expected ∧ gateChecks submitted expected := by
  classical
  intro submitted expected h
  have hs : successful submitted expected := h
  constructor
  · change slotsUsed submitted expected ≤ 2
    simp [slotsUsed, hs, requestChunks]
  · constructor
    · intro r hr
      simp [verifiedLedger, hs]
      exact hr
    · intro r hr
      simp [processedLedger, hs, requestChunks]
      exact hr

theorem invocation_plan : requestChunks = [[.summary,.exceptions],[.totals,.audit]] := by rfl
-- reportsMatch is exactly the successful per-item CSV equality check against service _expected.
-- The caller must implement build_reports to generate those expected CSV contents.
