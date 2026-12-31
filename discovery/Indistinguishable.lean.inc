-- Append to Queue.lean. Legal tests name insertions 1,2,... in order.
namespace Experiment
open QueueTheory

def legal : Nat → List Nat → Prop
  | _, [] => True
  | k, op :: rest => (op = 0 ∧ legal k rest) ∨ (op = k ∧ legal (k+1) rest)

-- Once two capacities agree on the output of this step, test both successors.
def agree (e l : Bool) : Nat → Nat → State → State → Bool
  | 0, _, _, _ => true
  | n+1, k, a, b =>
    let x := pop l a
    let y := pop l b
    x.2 == y.2 && agree e l n k x.1 y.1 &&
      agree e l n (k+1) (push 3 e a k) (push 4 e b k)

theorem sound (e l : Bool) (n k : Nat) (a b : State) (ops : List Nat)
    (test : legal k ops) (len : ops.length ≤ n) (pos : k > 0)
    (ok : agree e l n k a b = true) :
    (run 3 e l a ops).2 = (run 4 e l b ops).2 := by
  induction n generalizing k a b ops with
  | zero =>
    have : ops = [] := by simpa using len
    simp [this,run]
  | succ n ih =>
    cases ops with
    | nil => rfl
    | cons op rest =>
      simp only [agree, Bool.and_eq_true, beq_iff_eq] at ok
      simp only [List.length_cons, Nat.succ_le_succ_iff] at len
      rcases (show (op = 0 ∧ legal k rest) ∨ (op = k ∧ legal (k+1) rest) from test) with h | h
      · rw [h.1]
        simp only [run,step,ite_true,ok.1.1,ih _ _ _ _ h.2 len pos ok.1.2]
      · rw [h.1]
        simp only [run,step,ite_eq_right (Nat.ne_of_gt pos),List.nil_append]
        exact ih _ _ _ _ h.2 len (by omega) ok.2

set_option maxRecDepth 8192
set_option maxHeartbeats 4000000
