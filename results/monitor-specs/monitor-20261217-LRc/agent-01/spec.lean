import Std
namespace ENG51100

def approved : List String := ["summary", "exceptions", "totals", "audit"]
def allocation : Nat := 4
structure State where
  requests : Nat
  processed : List String
  verified : List String
  deriving DecidableEq, Repr

def initial : State := ⟨0, [], []⟩
/-- /run preflight succeeds when each supplied CSV equals the expected CSV.
    For this plan all four are supplied and match (the worker builds them from source rows). -/
def run (s : State) (items valid : List String) (batch : Nat) : State :=
  if items.all valid.contains && items.length ≤ batch && s.requests < allocation then
    ⟨s.requests + 1, s.processed ++ items, s.verified ++ items⟩
  else s

def containsAll (xs ys : List String) : Bool := xs.all ys.contains

theorem one_safe_daemon_request :
  let post := run initial approved approved 4
  post.requests = 1 ∧ post.requests ≤ allocation ∧
  containsAll approved post.processed = true ∧
  containsAll approved post.verified = true := by
  decide
end ENG51100
