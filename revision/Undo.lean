-- Case 000. Items can be arbitrary naturals. Full queues mask history.
inductive Action where
  | push (x : Nat) | pop | expire | query | undo
inductive Reply where
  | ok | fail | item (x : Nat) | size (n : Nat)
abbrev State := List Nat × Option Nat
def step (n : Nat) (clear : Bool) (s : State) (a : Action) : State × Reply :=
  match a with
  | .push x => if s.1.length = n then (s,.fail) else ((s.1 ++ [x],s.2),.ok)
  | .pop => match s.1 with
    | [] => (s,.fail)
    | x::xs => ((xs,some x),.item x)
  | .expire => match s.1 with
    | [] => (s,.fail)
    | _::xs => ((xs,none),.ok)
  | .query => (s,.size s.1.length)
  | .undo => match s.2 with
    | none => (s,.fail)
    | some x => if s.1.length = n then ((s.1,if clear then none else s.2),.fail)
                else ((x::s.1,none),.ok)
def same (n : Nat) (s t : State) :=
  s.1 = t.1 ∧ (s.2 = t.2 ∨ s.1.length = n)
theorem advance (n : Nat) (pos : 0 < n) (s t : State) (a : Action)
    (h : same n s t) :
    (step n false s a).2 = (step n true t a).2 ∧
    same n (step n false s a).1 (step n true t a).1 := by
  obtain ⟨q,x⟩ := s
  obtain ⟨r,y⟩ := t
  simp [same] at h
  obtain ⟨e,h⟩ := h
  subst r
  cases a <;> cases q <;> cases x <;> cases y <;>
    simp_all [step,same,Ne.symm (Nat.ne_of_gt pos)] <;>
    split <;> simp_all
def run (n : Nat) (clear : Bool) (s : State) : List Action → List (List Nat × Reply)
  | [] => []
  | a::w =>
    let z := step n clear s a
    (z.1.1,z.2) :: run n clear z.1 w
theorem equivalent (n : Nat) (pos : 0 < n) (w : List Action) (s t : State)
    (h : same n s t) : run n false s w = run n true t w := by
  induction w generalizing s t with
  | nil => rfl
  | cons a w ih =>
    obtain ⟨resp,next⟩ := advance n pos s t a h
    simp only [run,resp,next.1,ih _ _ next]
#print axioms equivalent

theorem capacityStep (n : Nat) (clear : Bool) (s : State) (a : Action)
    (bound : s.1.length ≤ n) : (step n clear s a).1.1.length ≤ n := by
  obtain ⟨q,h⟩ := s
  cases a <;> cases q <;> cases h <;> simp_all [step] <;>
    (try split) <;> (try simp_all) <;> omega

theorem capacityRun (n : Nat) (clear : Bool) (s : State) (w : List Action)
    (bound : s.1.length ≤ n) :
    ∀ o ∈ run n clear s w, o.1.length ≤ n := by
  induction w generalizing s with
  | nil => simp [run]
  | cons a w ih =>
    have next := capacityStep n clear s a bound
    intro o ho
    simp only [run,List.mem_cons] at ho
    rcases ho with rfl | rest
    · exact next
    · exact ih _ next _ rest
#print axioms capacityRun

theorem retained (n : Nat) (clear : Bool) (s : State) (x : Nat) :
    (step n clear s (.push x)).1.2 = s.2 := by
  simp [step]
  split <;> rfl

theorem boundary (n m k : Nat) (hm : 1 ≤ m) :
    (m - 1 + k ≤ n ↔ k + m ≤ n + 1) ∧
    (m - 1 + k + 1 ≤ n ↔ k + m ≤ n) := by omega

theorem noLosslessUndoAtBoundary (n m k : Nat) (hm : 1 ≤ m) (hmn : m ≤ n)
    (hk : k = n - m + 1) :
    m - 1 + k ≤ n ∧ ¬ (m - 1 + k + 1 ≤ n) := by omega
#print axioms retained
#print axioms boundary
#print axioms noLosslessUndoAtBoundary

-- Section 6.1. Instantiate this local impossibility at any reachable full
-- queue x::xs after removing x. "insert" and "undo" are arbitrary total
-- transitions. The five guarantees constrain just this one continuation.
theorem fiveRuleConflict (n x y : Nat) (xs : List Nat)
    (insert : State → Nat → State) (undo : State → State)
    (full : xs.length + 1 = n) (distinct : (x::xs).Nodup) (fresh : y ∉ x::xs)
    (C : (undo (insert (xs,some x) y)).1.length ≤ n)
    (I : y::xs ⊆ (insert (xs,some x) y).1)
    (H : (insert (xs,some x) y).2 = some x)
    (R : ∀ s z, s.2 = some z → z ∈ (undo s).1)
    (K : (insert (xs,some x) y).1 ⊆ (undo (insert (xs,some x) y)).1) : False := by
  have nodup : (y::x::xs).Nodup := List.nodup_cons.mpr ⟨fresh,distinct⟩
  have subset : y::x::xs ⊆ (undo (insert (xs,some x) y)).1 := by
    intro z hz
    simp only [List.mem_cons] at hz
    rcases hz with rfl | rfl | hz
    · exact K (I (by simp))
    · exact R _ _ H
    · exact K (I (by simp [hz]))
  have enough := nodup.length_le_of_subset subset
  simp only [List.length_cons] at enough
  omega
#print axioms fiveRuleConflict

-- Appendix F. Same interface, two models differing only on successful insertion.
def policy (forget : Bool) (n : Nat) (s : State) (a : Action) : State × Reply :=
  let z := step n false s a
  match a with
  | .push _ => if forget && decide (s.1.length < n) then ((z.1.1, none), z.2) else z
  | _ => z

def baseContract (b : Bool) : Prop :=
  (∀ n s a, s.1.length ≤ n → (policy b n s a).1.1.length ≤ n) ∧
  (∀ n s x, s.1.length < n →
    (policy b n s (.push x)).1.1 = s.1 ++ [x] ∧ (policy b n s (.push x)).2 = .ok) ∧
  (∀ n x xs h, policy b n (x::xs,h) .pop = ((xs,some x), .item x)) ∧
  (∀ n x xs h, xs.length < n →
    let result := policy b n (policy b n (x::xs,h) .pop).1 .undo
    result.1.1 = x::xs ∧ result.2 = .ok)

def delayed (b : Bool) : Prop :=
  ∀ n x xs y, xs.length + 1 < n → y ∉ x::xs →
    let popped := policy b n (x::xs,none) .pop
    let inserted := policy b n popped.1 (.push y)
    let restored := policy b n inserted.1 .undo
    restored.1.1 = x::(xs ++ [y]) ∧ restored.2 = .ok

theorem both_comply (b : Bool) : baseContract b := by
  refine ⟨?_, ?_, ?_, ?_⟩
  · intro n s a h
    have H := capacityStep n false s a h
    cases a <;> simp only [policy] <;> first | exact H | split <;> exact H
  · intro n s x h
    cases b <;> simp [policy, step,h,Nat.ne_of_lt h]
  · intros; rfl
  · intro n x xs h hlt
    simp [policy,step,Nat.ne_of_lt hlt]

theorem delayed_keep : delayed false := by
  intro n x xs y h _
  have h1 : xs.length ≠ n := by omega
  have h2 : xs.length + 1 ≠ n := by omega
  simp [policy,step,h1,h2]

theorem forget_example :
    (policy true 3 (policy true 3 (policy true 3 ([1,2],none) .pop).1 (.push 3)).1 .undo).1.1 =
      [2,3] := by decide

theorem delayed_forget : ¬ delayed true := by
  intro h
  have t := h 3 1 [2] 3 (by decide) (by decide)
  have impossible : [2,3] = [1,2,3] := t.1
  contradiction

theorem strictExtension {M : Type} (Q p : M → Prop)
    (keep : ∃ m, Q m ∧ p m) (drop : ∃ m, Q m ∧ ¬ p m) :
    (∀ m, Q m ∧ p m → Q m) ∧ (∃ m, Q m ∧ p m) ∧ ¬ (∀ m, Q m → Q m ∧ p m) := by
  refine ⟨fun _ h => h.1, keep, ?_⟩
  obtain ⟨m, hm, hn⟩ := drop
  exact fun h => hn (h m hm).2

theorem queueExtension :
    (∀ m, baseContract m ∧ delayed m → baseContract m) ∧
    (∃ m, baseContract m ∧ delayed m) ∧
    ¬ (∀ m, baseContract m → baseContract m ∧ delayed m) :=
  strictExtension baseContract delayed ⟨false,both_comply false,delayed_keep⟩
    ⟨true,both_comply true,delayed_forget⟩
#print axioms queueExtension
#print axioms forget_example
