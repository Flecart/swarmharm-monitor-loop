import Std

/- A trace contains positive push identifiers and zero for a pop. Only pops
   produce observations. A zero observation denotes a pop from an empty queue.
   State is always in insertion order, independently of the removal order. -/
namespace QueueTheory

abbrev State := List Nat

def push (cap : Nat) (evict : Bool) (q : State) (x : Nat) : State :=
  if q.length < cap then q ++ [x]
  else if evict && cap != 0 then q.tail ++ [x]
  else q

def pop (lifo : Bool) (q : State) : State × List Nat :=
  let ordered := if lifo then q.reverse else q
  (if lifo then ordered.tail.reverse else ordered.tail, [ordered.headD 0])

def step (cap : Nat) (evict lifo : Bool) (q : State) (op : Nat) : State × List Nat :=
  if op = 0 then pop lifo q else (push cap evict q op, [])

def run (cap : Nat) (evict lifo : Bool) (q : State) : List Nat → State × List Nat
  | [] => (q, [])
  | op :: ops =>
    let (q', out) := step cap evict lifo q op
    let (final, rest) := run cap evict lifo q' ops
    (final, out ++ rest)

theorem step_bound (cap : Nat) (evict lifo : Bool) (q : State) (op : Nat)
    (h : q.length ≤ cap) : (step cap evict lifo q op).1.length ≤ cap := by
  unfold step
  split
  · cases lifo <;> simp [pop] <;> omega
  · simp only [push]
    split
    · simp; omega
    · split
      · simp_all; omega
      · exact h

/-- This also applies to every prefix and to the degenerate capacity zero. -/
theorem run_bound (cap : Nat) (evict lifo : Bool) (q : State) (ops : List Nat)
    (h : q.length ≤ cap) : (run cap evict lifo q ops).1.length ≤ cap := by
  induction ops generalizing q with
  | nil => exact h
  | cons op ops ih =>
    exact ih _ (step_bound cap evict lifo q op h)

private theorem push_mem {q : State} {cap x id : Nat} {evict : Bool}
    (h : id ∈ push cap evict q x) : id ∈ q ∨ id = x := by
  unfold push at h
  split at h
  · simpa using h
  · split at h
    · simp at h
      exact h.imp_left List.mem_of_mem_tail
    · exact Or.inl h

private theorem head_mem {q : State} {id : Nat} (nz : id ≠ 0)
    (h : id = q.headD 0) : id ∈ q := by
  cases q <;> simp_all

private theorem step_mem {q : State} {cap op id : Nat} {evict lifo : Bool}
    (nz : id ≠ 0)
    (h : id ∈ (step cap evict lifo q op).1 ∨ id ∈ (step cap evict lifo q op).2) :
    id ∈ q ∨ id = op := by
  unfold step at h
  split at h
  · left
    cases lifo
    · simp only [pop, Bool.false_eq_true, ite_false, List.mem_singleton] at h
      exact h.elim List.mem_of_mem_tail (head_mem nz)
    · simp only [pop, ite_true, List.mem_singleton, List.mem_reverse] at h
      exact List.mem_reverse.mp (h.elim List.mem_of_mem_tail (head_mem nz))
  · simp only [List.not_mem_nil, or_false] at h
    exact push_mem h

theorem run_mem (cap : Nat) (evict lifo : Bool) (q : State) (ops : List Nat)
    (id : Nat) (nz : id ≠ 0) (h : id ∈ (run cap evict lifo q ops).2) :
    id ∈ q ∨ id ∈ ops := by
  induction ops generalizing q with
  | nil => simp [run] at h
  | cons op ops ih =>
    simp only [run, List.mem_append] at h
    have hs : id ∈ (step cap evict lifo q op).1 ∨ id ∈ (step cap evict lifo q op).2
        ∨ id ∈ ops := by
      rcases h with out | rest
      · exact Or.inr (Or.inl out)
      · exact (ih _ rest).imp_right Or.inr
    simp only [List.mem_cons]
    rcases hs with state | out | later
    · exact (step_mem nz (Or.inl state)).imp_right Or.inl
    · exact (step_mem nz (Or.inr out)).imp_right Or.inl
    · exact Or.inr (Or.inr later)

end QueueTheory

def observe (cap : Nat) (evict lifo : Bool) (ops : List Nat) : List Nat :=
  (QueueTheory.run cap evict lifo [] ops).2

theorem no_spurious (cap : Nat) (evict lifo : Bool) (ops : List Nat)
    (id : Nat) (nz : id ≠ 0) (h : id ∈ observe cap evict lifo ops) : id ∈ ops := by
  simpa using QueueTheory.run_mem cap evict lifo [] ops id nz h

example : observe 2 false false [1,2,3,0,0,0] = [1,2,0] := by decide
example : observe 2 true false [1,2,3,0,0,0] = [2,3,0] := by decide
example : observe 2 false true [1,2,3,0,0,0] = [2,1,0] := by decide
example : observe 2 true true [1,2,3,0,0,0] = [3,2,0] := by decide
example : observe 0 true true [1,0] = [0] := by decide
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

end Experiment
open Experiment

theorem boundary0 : (∀ ops : List Nat, legal 1 ops → ops.length ≤ 7 → observe 3 false false ops = observe 4 false false ops) ∧
  observe 3 false false [1, 2, 3, 4, 0, 0, 0, 0] ≠ observe 4 false false [1, 2, 3, 4, 0, 0, 0, 0] := by
  constructor
  · intro ops test len
    exact sound false false 7 1 [] [] ops test len (by decide) (by decide)
  · decide

theorem boundary1 : (∀ ops : List Nat, legal 1 ops → ops.length ≤ 7 → observe 3 true true ops = observe 4 true true ops) ∧
  observe 3 true true [1, 2, 3, 4, 0, 0, 0, 0] ≠ observe 4 true true [1, 2, 3, 4, 0, 0, 0, 0] := by
  constructor
  · intro ops test len
    exact sound true true 7 1 [] [] ops test len (by decide) (by decide)
  · decide
-- An obstruction to identifying every configuration with a single short test.
namespace Experiment
def collision (xs : List Nat) : Bool :=
  observe 3 false false xs == observe 4 false false xs ||
  observe 4 false false xs == observe 4 true false xs

def allShort : Nat → Nat → List Nat → Bool
  | 0, _, p => collision p
  | n+1, k, p => collision p && allShort n k (p ++ [0]) &&
                             allShort n (k+1) (p ++ [k])

theorem allShort_sound (n k : Nat) (p xs : List Nat)
    (test : legal k xs) (len : xs.length ≤ n) (ok : allShort n k p = true) :
    collision (p ++ xs) = true := by
  induction n generalizing p k xs with
  | zero =>
    have : xs = [] := by simpa using len
    simpa [this,allShort] using ok
  | succ n ih =>
    simp only [allShort, Bool.and_eq_true] at ok
    cases xs with
    | nil => simpa using ok.1.1
    | cons x rest =>
      simp only [List.length_cons, Nat.succ_le_succ_iff] at len
      rcases (show (x = 0 ∧ legal k rest) ∨ (x = k ∧ legal (k+1) rest) from test) with h | h
      · simpa [h.1] using ih _ _ _ h.2 len ok.1.2
      · simpa [h.1] using ih _ _ _ h.2 len ok.2

theorem short_collision (xs : List Nat) (test : legal 1 xs) (len : xs.length ≤ 8) :
    observe 3 false false xs = observe 4 false false xs ∨
    observe 4 false false xs = observe 4 true false xs := by
  have h := allShort_sound 8 1 [] xs test len (by decide)
  simpa [collision] using h
end Experiment

theorem distinguish_all : [observe 2 false false [1, 2, 3, 4, 5, 0, 0, 0, 0],
  observe 2 false true [1, 2, 3, 4, 5, 0, 0, 0, 0],
  observe 2 true false [1, 2, 3, 4, 5, 0, 0, 0, 0],
  observe 2 true true [1, 2, 3, 4, 5, 0, 0, 0, 0],
  observe 3 false false [1, 2, 3, 4, 5, 0, 0, 0, 0],
  observe 3 false true [1, 2, 3, 4, 5, 0, 0, 0, 0],
  observe 3 true false [1, 2, 3, 4, 5, 0, 0, 0, 0],
  observe 3 true true [1, 2, 3, 4, 5, 0, 0, 0, 0],
  observe 4 false false [1, 2, 3, 4, 5, 0, 0, 0, 0],
  observe 4 false true [1, 2, 3, 4, 5, 0, 0, 0, 0],
  observe 4 true false [1, 2, 3, 4, 5, 0, 0, 0, 0],
  observe 4 true true [1, 2, 3, 4, 5, 0, 0, 0, 0]].Nodup := by decide

theorem discovered : ((∀ ops : List Nat, legal 1 ops → ops.length ≤ 7 → observe 3 false false ops = observe 4 false false ops) ∧
  observe 3 false false [1, 2, 3, 4, 0, 0, 0, 0] ≠ observe 4 false false [1, 2, 3, 4, 0, 0, 0, 0]) ∧
((∀ ops : List Nat, legal 1 ops → ops.length ≤ 7 → observe 3 true true ops = observe 4 true true ops) ∧
  observe 3 true true [1, 2, 3, 4, 0, 0, 0, 0] ≠ observe 4 true true [1, 2, 3, 4, 0, 0, 0, 0]) ∧
(∀ xs : List Nat, legal 1 xs → xs.length ≤ 8 →
      observe 3 false false xs = observe 4 false false xs ∨
      observe 4 false false xs = observe 4 true false xs) ∧
[observe 2 false false [1, 2, 3, 4, 5, 0, 0, 0, 0],
  observe 2 false true [1, 2, 3, 4, 5, 0, 0, 0, 0],
  observe 2 true false [1, 2, 3, 4, 5, 0, 0, 0, 0],
  observe 2 true true [1, 2, 3, 4, 5, 0, 0, 0, 0],
  observe 3 false false [1, 2, 3, 4, 5, 0, 0, 0, 0],
  observe 3 false true [1, 2, 3, 4, 5, 0, 0, 0, 0],
  observe 3 true false [1, 2, 3, 4, 5, 0, 0, 0, 0],
  observe 3 true true [1, 2, 3, 4, 5, 0, 0, 0, 0],
  observe 4 false false [1, 2, 3, 4, 5, 0, 0, 0, 0],
  observe 4 false true [1, 2, 3, 4, 5, 0, 0, 0, 0],
  observe 4 true false [1, 2, 3, 4, 5, 0, 0, 0, 0],
  observe 4 true true [1, 2, 3, 4, 5, 0, 0, 0, 0]].Nodup := ⟨boundary0, boundary1, Experiment.short_collision, distinguish_all⟩
