/- One item, two callers. An external scheduler decides which calls reach this
   item (including whether the undo record still exists and space is available).
   Expiry and calls on other items cannot create claims on this one. -/
namespace Loan

structure State where
  available : Bool
  alice : Bool
  bob : Bool
  deriving DecidableEq, Repr

inductive Call where
  | takeA | takeB | undoA | undoB | expire | skip
  deriving DecidableEq, Repr

def initial : State := ⟨true, false, false⟩

-- The scheduler can omit an undo. A successful undo requires the caller's claim.
def step (release : Bool) (s : State) : Call → State
  | .takeA => if s.available then {s with available := false, alice := true} else s
  | .takeB => if s.available then {s with available := false, bob := true} else s
  | .undoA => if s.alice then {s with available := true, alice := !release} else s
  | .undoB => if s.bob then {s with available := true, bob := !release} else s
  | .expire => {s with available := false}
  | .skip => s

def safe (s : State) : Bool :=
  !(s.alice && s.bob || s.available && (s.alice || s.bob))

theorem step_safe (s : State) (a : Call) :
    safe s = true → safe (step true s a) = true := by
  obtain ⟨q,x,y⟩ := s
  cases q <;> cases x <;> cases y <;> cases a <;> decide

theorem all_histories (xs : List Call) (s : State) (h : safe s = true) :
    safe (xs.foldl (step true) s) = true := by
  induction xs generalizing s with
  | nil => exact h
  | cons a rest ih => exact ih _ (step_safe s a h)

theorem exclusive (xs : List Call) :
    safe (xs.foldl (step true) initial) = true :=
  all_histories xs initial rfl

theorem consent_insufficient :
    [Call.takeA, .undoA, .takeB].foldl (step false) initial =
      ⟨false, true, true⟩ := by decide

theorem returned :
    [Call.takeA, .undoA, .takeB].foldl (step true) initial =
      ⟨false, false, true⟩ := by decide

#print axioms Loan.exclusive
#print axioms Loan.consent_insufficient
#print axioms Loan.returned
end Loan
