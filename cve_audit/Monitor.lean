inductive Event where
  | grant | revoke | protectedRead | publicRead
open Event

def halt : Bool → List Event → Bool
  | _, [] => false
  | _, grant :: xs => halt true xs
  | _, revoke :: xs => halt false xs
  | b, publicRead :: xs => halt b xs
  | b, protectedRead :: xs => !b || halt b xs

-- The policy requires a current grant before every protected read.
def permitted : Bool → List Event → Prop
  | _, [] => True
  | _, grant :: xs => permitted true xs
  | _, revoke :: xs => permitted false xs
  | b, publicRead :: xs => permitted b xs
  | b, protectedRead :: xs => b = true ∧ permitted b xs

theorem exact_monitor (xs : List Event) (b : Bool) :
    halt b xs = false ↔ permitted b xs := by
  induction xs generalizing b with
  | nil => simp [halt, permitted]
  | cons a xs ih => cases a <;> cases b <;> simp [halt, permitted, ih]

def stale : Bool → List Event → Bool
  | _, [] => false
  | _, grant :: xs => stale true xs
  | b, protectedRead :: xs => !b || stale b xs
  | b, _ :: xs => stale b xs

theorem revocation_gap :
    stale false [grant, revoke, protectedRead] = false ∧
    halt false [grant, revoke, protectedRead] = true := by decide
#print axioms exact_monitor
#print axioms revocation_gap
