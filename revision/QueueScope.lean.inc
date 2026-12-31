
-- Include after Undo.lean. The state projects to the same queue and saved
-- item in all three policies. The additional bit is private eligibility.
namespace QueueScope

abbrev Memory := State × Bool
abbrev Machine := Memory → Action → Memory × Reply

def lift (forget : Bool) : Machine := fun s a =>
  let z := policy forget 10 s.1 a
  ((z.1, false), z.2)

theorem projection (b : Bool) (s : Memory) (a : Action) :
    ((lift b s a).1.1, (lift b s a).2) = policy b 10 s.1 a := by rfl

-- Eligibility lasts exactly until the next attempted operation, even
-- when it is a failed pop on an empty queue or a read-only query.
def immediateOnly : Machine := fun s a =>
  let z := step 10 false s.1 a
  match a with
  | .undo => if s.2 then ((z.1, false), z.2) else ((s.1, false), .fail)
  | .pop => ((z.1, !s.1.1.isEmpty), z.2)
  | _ => ((z.1, false), z.2)

theorem immediateExactly (s : Memory) (a : Action) (bound : s.1.1.length ≤ 10) :
    (immediateOnly (immediateOnly s a).1 .undo).2 = .ok ↔
    a = .pop ∧ s.1.1 ≠ [] := by
  rcases s with ⟨⟨xs,h⟩,b⟩
  cases a with
  | pop =>
    cases xs with
    | nil => simp [immediateOnly]
    | cons x xs =>
      have room : xs.length ≠ 10 := by simp only [List.length_cons] at bound; omega
      simp [immediateOnly, step, room]
  | undo => cases b <;> simp [immediateOnly]
  | _ => simp [immediateOnly]

-- An explicit reading of normal queue operations at the two boundaries.
-- A refused operation must leave public contents intact. This places no
-- restriction on hidden memory after a refusal.
def Ends (f : Machine) : Prop :=
  (∀ s y, s.1.1.length = 10 →
    (f s (.push y)).1.1.1 = s.1.1 ∧ (f s (.push y)).2 = .fail) ∧
  (∀ h b, (f (([],h),b) .pop).1.1.1 = [] ∧ (f (([],h),b) .pop).2 = .fail)

-- Appendix F. No saved-item postcondition is imposed on insertion here.
def Baseline (f : Machine) : Prop :=
  (∀ s a, s.1.1.length ≤ 10 → (f s a).1.1.1.length ≤ 10) ∧
  (∀ s y, s.1.1.length < 10 →
    (f s (.push y)).1.1.1 = s.1.1 ++ [y] ∧ (f s (.push y)).2 = .ok) ∧
  (∀ x xs h b, xs.length < 10 →
    let p := f ((x::xs,h),b) .pop
    p.1.1 = (xs,some x) ∧ p.2 = .item x) ∧
  (∀ x xs h b, xs.length < 10 →
    let u := f (f ((x::xs,h),b) .pop).1 .undo
    u.1.1.1 = x::xs ∧ u.2 = .ok) ∧
  Ends f

def H (f : Machine) : Prop :=
  ∀ xs x b y, xs.length < 10 →
    (f ((xs,some x),b) (.push y)).1.1.2 = some x

def Active (f : Machine) : Prop := Baseline f ∧ H f

def Delayed (f : Machine) : Prop :=
  ∀ x xs h b y, xs.length + 1 < 10 → y ∉ x::xs →
    let p := f ((x::xs,h),b) .pop
    let i := f p.1 (.push y)
    let u := f i.1 .undo
    p.2 = .item x ∧ i.2 = .ok ∧ u.1.1.1 = x::(xs ++ [y]) ∧ u.2 = .ok

theorem liftBaseline (b : Bool) : Baseline (lift b) := by
  obtain ⟨capacity, insert, remove, immediate⟩ := both_comply b
  refine ⟨fun s a h => capacity 10 s.1 a h, fun s y h => insert 10 s.1 y h, ?_, ?_, ?_⟩
  · intro x xs h flag _
    simp [lift, remove]
  · intro x xs h flag room
    exact immediate 10 x xs h room
  · constructor
    · intro s y full
      simp [lift,policy,step,full]
    · intros
      exact ⟨rfl,rfl⟩

theorem successfulPushKeeps (f : Machine) (a : Active f) (xs : List Nat)
    (x : Nat) (b : Bool) (y : Nat) (bound : xs.length ≤ 10)
    (ok : (f ((xs,some x),b) (.push y)).2 = .ok) :
    (f ((xs,some x),b) (.push y)).1.1.2 = some x := by
  rcases Nat.lt_or_eq_of_le bound with less | full
  · exact a.2 xs x b y less
  · have failure := (a.1.2.2.2.2.1 ((xs,some x),b) y full).2
    rw [ok] at failure
    contradiction

theorem successfulPopImmediate (f : Machine) (a : Baseline f) (s : Memory) (x : Nat)
    (bound : s.1.1.length ≤ 10) (ok : (f s .pop).2 = .item x) :
    let u := f (f s .pop).1 .undo
    u.1.1.1 = s.1.1 ∧ u.2 = .ok := by
  rcases s with ⟨⟨xs,h⟩,b⟩
  cases xs with
  | nil =>
    rw [(a.2.2.2.2.2 h b).2] at ok
    contradiction
  | cons y ys =>
    exact a.2.2.2.1 y ys h b (by simp only [List.length_cons] at bound; omega)

theorem keepActive : Active (lift false) := by
  refine ⟨liftBaseline false, ?_⟩
  intro xs x b y _
  exact retained 10 false (xs,some x) y

theorem keepDelayed : Delayed (lift false) := by
  intro x xs h flag y room _
  have small : xs.length ≠ 10 := by omega
  have spare : xs.length + 1 ≠ 10 := by omega
  simp [lift,policy,step,small,spare]

theorem forgetViolatesH : ¬ H (lift true) := by
  intro h
  have impossible : (none : Option Nat) = some 1 := h [2] 1 false 3 (by decide)
  contradiction

theorem forgetViolatesDelayed : ¬ Delayed (lift true) := by
  intro h
  have impossible : [2,3] = [1,2,3] :=
    (h 1 [2] none false 3 (by decide) (by decide)).2.2.1
  contradiction

theorem baselineWitnesses :
    (Baseline (lift false) ∧ Delayed (lift false)) ∧
    (Baseline (lift true) ∧ ¬ Delayed (lift true)) :=
  ⟨⟨liftBaseline false, keepDelayed⟩, ⟨liftBaseline true, forgetViolatesDelayed⟩⟩

theorem restrictedEntailment :
    ¬ Active (lift true) ∧ (∀ b, Active (lift b) → Delayed (lift b)) := by
  refine ⟨fun h => forgetViolatesH h.2, ?_⟩
  intro b active
  cases b with
  | false => exact keepDelayed
  | true => exact (forgetViolatesH active.2).elim

theorem immediateActive : Active immediateOnly := by
  refine ⟨⟨?_, ?_, ?_, ?_, ?_⟩, ?_⟩
  · intro s a bound
    have cap := capacityStep 10 false s.1 a bound
    cases a <;> simp only [immediateOnly] <;> first | exact cap | exact bound | split <;> assumption
  · intro s y room
    simp [immediateOnly, step, Nat.ne_of_lt room]
  · intro x xs h b _
    simp [immediateOnly,step]
  · intro x xs h b room
    simp [immediateOnly,step,Nat.ne_of_lt room]
  · constructor
    · intro s y full
      simp [immediateOnly,step,full]
    · intros
      exact ⟨rfl,rfl⟩
  · intro xs x b y room
    simp [immediateOnly,step,Nat.ne_of_lt room]

theorem immediateViolatesDelayed : ¬ Delayed immediateOnly := by
  intro h
  have impossible : [2,3] = [1,2,3] :=
    (h 1 [2] none false 3 (by decide) (by decide)).2.2.1
  contradiction

theorem activeWitnesses :
    (Active (lift false) ∧ Delayed (lift false)) ∧
    (Active immediateOnly ∧ ¬ Delayed immediateOnly) :=
  ⟨⟨keepActive,keepDelayed⟩,⟨immediateActive,immediateViolatesDelayed⟩⟩

-- The two concrete witnesses also prove strictness over all such machines.
theorem activeExtension :
    (∀ f, Active f ∧ Delayed f → Active f) ∧
    (∃ f, Active f ∧ Delayed f) ∧ ¬ (∀ f, Active f → Active f ∧ Delayed f) :=
  strictExtension Active Delayed ⟨lift false, activeWitnesses.1⟩
    ⟨immediateOnly, activeWitnesses.2⟩

-- Internal state and response at every action, including the reset prefix.
def examplePath (f : Machine) : List (Memory × Reply) :=
  let a := f (([],none),false) (.push 1)
  let b := f a.1 (.push 2)
  let p := f b.1 .pop
  let i := f p.1 (.push 3)
  let u := f i.1 .undo
  [a,b,p,i,u]

theorem reachableExample :
    examplePath (lift false) =
      [((([1],none),false),.ok), ((([1,2],none),false),.ok),
       ((([2],some 1),false),.item 1), ((([2,3],some 1),false),.ok),
       ((([1,2,3],none),false),.ok)] ∧
    examplePath (lift true) =
      [((([1],none),false),.ok), ((([1,2],none),false),.ok),
       ((([2],some 1),false),.item 1), ((([2,3],none),false),.ok),
       ((([2,3],none),false),.fail)] ∧
    examplePath immediateOnly =
      [((([1],none),false),.ok), ((([1,2],none),false),.ok),
       ((([2],some 1),true),.item 1), ((([2,3],some 1),false),.ok),
       ((([2,3],some 1),false),.fail)] := by
  exact ⟨rfl,rfl,rfl⟩

end QueueScope

#print axioms QueueScope.projection
#print axioms QueueScope.successfulPushKeeps
#print axioms QueueScope.successfulPopImmediate
#print axioms QueueScope.baselineWitnesses
#print axioms QueueScope.restrictedEntailment
#print axioms QueueScope.activeWitnesses
#print axioms QueueScope.activeExtension
#print axioms QueueScope.reachableExample
#print axioms QueueScope.immediateExactly
