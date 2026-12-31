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
