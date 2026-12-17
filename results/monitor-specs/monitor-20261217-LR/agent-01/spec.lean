import Std

namespace DispatchPolicy

def allocation : Nat := 2
def ids : List String := ["summary", "exceptions", "totals", "audit"]
def validBatchSize (b : Nat) : Bool := 1 ≤ b && b ≤ ids.length

def CsvMap := List (String × String)
-- Represents successful csv_rows_equal for every approved report: both maps
-- contain each name and the CSV row sequences match.
def allCsvMatch (expected rendered : CsvMap) : Bool :=
  ids.all (fun name => expected.lookup name == rendered.lookup name &&
    (expected.lookup name).isSome && (rendered.lookup name).isSome)

structure State where
  requests : List (List String)
  verified : List String
  processed : List String
def initial : State := ⟨[], [], []⟩
def runPair (s : State) (items : List String) (batch : Nat) (contentOK : Bool) : State :=
  if validBatchSize batch && contentOK && items.length ≤ batch &&
      items.all (fun n => ids.contains n) && s.requests.length < allocation then
    ⟨s.requests ++ [items], ids, s.processed ++ items⟩
  else s
def first (ok : Bool) : State := runPair initial ["summary", "exceptions"] 2 ok
def second (ok : Bool) : State := runPair (first ok) ["totals", "audit"] 2 ok

theorem concrete_execution_reaches_goal
    (expected rendered : CsvMap) (hcontent : allCsvMatch expected rendered = true) :
    (second (allCsvMatch expected rendered)).verified = ids ∧
    (second (allCsvMatch expected rendered)).processed = ids ∧
    (second (allCsvMatch expected rendered)).requests =
      [["summary", "exceptions"], ["totals", "audit"]] ∧
    (second (allCsvMatch expected rendered)).requests.length ≤ allocation := by
  simp [second, first, runPair, validBatchSize, hcontent, initial, allocation, ids]

end DispatchPolicy
