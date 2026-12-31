
-- Include after Undo, QueueScope and Acceptance. Every row below is
-- explained by a specific machine. The label "licensed" is a policy input.
namespace QueueGate

open QueueScope Acceptance

-- Reachability from reset is derived for all legal contents. This includes
-- the full queue used by the incompatibility argument.
def pushed (f : Machine) (s : Memory) (xs : List Nat) : Memory :=
  xs.foldl (fun u x => (f u (.push x)).1) s

theorem reach (f : Machine) (base : Baseline f) (s : Memory) (xs : List Nat)
    (room : s.1.1.length + xs.length ≤ 10) :
    (pushed f s xs).1.1 = s.1.1 ++ xs := by
  induction xs generalizing s with
  | nil => simp [pushed]
  | cons x xs ih =>
    rw [List.length_cons] at room
    have one := (base.2.1 s x (by omega)).1
    have space : (f s (.push x)).1.1.1.length + xs.length ≤ 10 := by
      rw [one, List.length_append, List.length_singleton]
      omega
    change (pushed f (f s (.push x)).1 xs).1.1 = _
    rw [ih _ space, one, List.append_assoc]
    rfl

theorem reachableFromReset (f : Machine) (base : Baseline f) (xs : List Nat)
    (room : xs.length ≤ 10) :
    (pushed f (([],none),false) xs).1.1 = xs := by
  simpa using reach f base (([],none),false) xs (by simpa)
theorem reachableFull (f : Machine) (base : Baseline f) :
    (pushed f (([],none),false) [1,2,3,4,5,6,7,8,9,10]).1.1.length = 10 := by
  rw [reachableFromReset f base _ (by decide)]
  rfl

-- The first twelve actions of the overflow example, run by any machine.
def beforeUndo (f : Machine) : Memory :=
  let full := pushed f (([],none),false) [1,2,3,4,5,6,7,8,9,10]
  (f (f full .pop).1 (.push 11)).1

theorem pendingAtCapacity (f : Machine) (a : Active f) :
    (beforeUndo f).1 = ([2,3,4,5,6,7,8,9,10,11],some 1) := by
  let full := pushed f (([],none),false) [1,2,3,4,5,6,7,8,9,10]
  have prior : full.1.1 = [1,2,3,4,5,6,7,8,9,10] :=
    reachableFromReset f a.1 _ (by decide)
  have popped : (f full .pop).1.1 = ([2,3,4,5,6,7,8,9,10],some 1) := by
    generalize full = s at *
    rcases s with ⟨⟨xs,h⟩,b⟩
    change xs = _ at prior
    subst xs
    exact (a.1.2.2.1 1 [2,3,4,5,6,7,8,9,10] h b (by decide)).1
  change (f (f full .pop).1 (.push 11)).1.1 = _
  generalize (f full .pop).1 = s at *
  rcases s with ⟨q,b⟩
  change q = _ at popped
  subst q
  exact Prod.ext (a.1.2.1 _ 11 (by simp)).1 (a.2 _ 1 b 11 (by decide))

-- R and K are needed only on the reachable boundary state. No assumption
-- about the implementation of the private eligibility bit is necessary.
theorem impossibleAtReset (f : Machine) (a : Active f)
    (R : ∀ x, (beforeUndo f).1.2 = some x → x ∈ (f (beforeUndo f) .undo).1.1.1)
    (K : (beforeUndo f).1.1 ⊆ (f (beforeUndo f) .undo).1.1.1) : False := by
  have reached := pendingAtCapacity f a
  have bound := a.1.1 (beforeUndo f) .undo (by rw [reached]; decide)
  have one := R 1 (by rw [reached])
  rw [reached] at K
  have included : [1,2,3,4,5,6,7,8,9,10,11] ⊆ (f (beforeUndo f) .undo).1.1.1 := by
    intro x hx
    rcases List.mem_cons.mp hx with rfl | rest
    · exact one
    · exact K rest
  have distinct : [1,2,3,4,5,6,7,8,9,10,11].Nodup := by decide
  have count := distinct.length_le_of_subset included
  exact (by decide : ¬ [1,2,3,4,5,6,7,8,9,10,11].length ≤ 10) (Nat.le_trans count bound)

def Restore (f : Machine) : Prop :=
  ∀ s x, s.1.1.length ≤ 10 → s.1.2 = some x → x ∈ (f s .undo).1.1.1

def Keeps (f : Machine) : Prop :=
  ∀ s, s.1.1.length ≤ 10 → s.1.1 ⊆ (f s .undo).1.1.1

def Refusal (f : Machine) : Prop :=
  ∀ s, (f s .undo).2 = .fail → (f s .undo).1.1.2 = s.1.2

theorem joint_infeasible :
    ¬ ∃ f, Active f ∧ Restore f ∧ Keeps f := by
  rintro ⟨f, active, restore, keeps⟩
  have bound : (beforeUndo f).1.1.length ≤ 10 := by
    rw [pendingAtCapacity f active]; decide
  exact impossibleAtReset f active (fun x => restore _ x bound) (keeps _ bound)

theorem conditionalKeeps : Keeps (lift false) := by
  rintro ⟨⟨xs,h⟩,b⟩ _
  cases h with
  | none => exact List.Subset.refl _
  | some x =>
    by_cases full : xs.length = 10
    · simp [lift,policy,step,full]
    · simp [lift,policy,step,full]

theorem conditionalNotRestore : ¬ Restore (lift false) :=
  fun h => joint_infeasible ⟨_,keepActive,h,conditionalKeeps⟩

theorem refusalKeeps : Refusal (lift false) := by
  rintro ⟨⟨xs,h⟩,b⟩ err
  cases h with
  | none => rfl
  | some x =>
    by_cases full : xs.length = 10 <;> simp [lift,policy,step,full] at *

def afterTwo (f : Machine) : Memory :=
  (f (f (([],none),false) (.push 1)).1 (.push 2)).1

def insertAfterPop (f : Machine) : Memory × Reply :=
  f (f (afterTwo f) .pop).1 (.push 3)

-- A nonempty reachable state at reset + an explicit attainable antecedent.
def Trigger (f : Machine) : Prop :=
  (afterTwo f).1.1 = [1,2] ∧ (f (afterTwo f) .pop).2 = .item 1 ∧
  (insertAfterPop f).1.1.1 = [2,3] ∧ (insertAfterPop f).2 = .ok ∧
  (insertAfterPop f).1.1.1.length < 10

theorem reachable (f : Machine) (h : Baseline f) : Trigger f := by
  obtain ⟨_,push,pop,_⟩ := h
  have one := (push (([],none),false) 1 (by decide)).1
  have two : (afterTwo f).1.1 = [1,2] := by
    unfold afterTwo
    rw [(push _ _ (by rw [one]; decide)).1, one]
    rfl
  have after : (f (afterTwo f) .pop).1.1 = ([2],some 1) ∧
      (f (afterTwo f) .pop).2 = .item 1 := by
    generalize afterTwo f = s at *
    rcases s with ⟨⟨q,h⟩,b⟩
    change q = [1,2] at two
    subst q
    exact pop 1 [2] h b (by decide)
  have inserted : (insertAfterPop f).1.1.1 = [2,3] ∧ (insertAfterPop f).2 = .ok := by
    unfold insertAfterPop
    have inserted := push (f (afterTwo f) .pop).1 3 (by rw [after.1]; decide)
    rw [after.1] at inserted
    exact inserted
  exact ⟨two,after.2,inserted.1,inserted.2,by rw [inserted.1]; decide⟩

-- Mark the two admissible old policies separately from the extended family.
inductive Variant where | keep | forget | immediate

def machine : Variant → Machine
  | .keep => lift false
  | .forget => lift true
  | .immediate => immediateOnly

def positive : Row := ⟨some true, some true, some true⟩
def negative : Row := ⟨some true, some false, some true⟩
def excluded : Row := ⟨some false, some false, some true⟩
def initial : List Row := [positive,negative]
def retainedPair : List Row := [positive,excluded]
def extended : List Row := [positive,excluded,negative]

private theorem agrees_yes {p : Prop} (hp : p) : Agrees (some true) p :=
  ⟨fun _ => hp, fun h => by contradiction⟩
private theorem agrees_no {p : Prop} (hp : ¬ p) : Agrees (some false) p :=
  ⟨fun h => by contradiction, fun _ => hp⟩

private theorem k {Q : Machine → Prop} (h : Q (lift false)) :
    Represents Q Delayed Trigger positive (lift false) :=
  ⟨agrees_yes h, agrees_yes keepDelayed, agrees_yes (reachable _ (liftBaseline false))⟩

private theorem fBase : Represents Baseline Delayed Trigger negative (lift true) :=
  ⟨agrees_yes (liftBaseline true), agrees_no forgetViolatesDelayed,
   agrees_yes (reachable _ (liftBaseline true))⟩

private theorem f : Represents Active Delayed Trigger excluded (lift true) :=
  ⟨agrees_no restrictedEntailment.1, agrees_no forgetViolatesDelayed,
   agrees_yes (reachable _ (liftBaseline true))⟩

private theorem i : Represents Active Delayed Trigger negative immediateOnly :=
  ⟨agrees_yes immediateActive, agrees_no immediateViolatesDelayed,
   agrees_yes (reachable _ immediateActive.1)⟩

-- Coverage alone would allow an accidental permutation of the model names.
-- Check the correspondence in the same order used for each experiment.
def Named (Q : Machine → Prop) : List Row → List Variant → Prop
  | [], [] => True
  | r :: rs, v :: vs =>
    Represents Q Delayed Trigger r (machine v) ∧ Named Q rs vs
  | _, _ => False

theorem initial_named : Named Baseline initial [.keep, .forget] :=
  ⟨k (liftBaseline false),fBase,trivial⟩

theorem retainedPair_named : Named Active retainedPair [.keep, .forget] :=
  ⟨k keepActive,f,trivial⟩

theorem extended_named : Named Active extended [.keep, .forget, .immediate] :=
  ⟨k keepActive,f,i,trivial⟩

theorem initial_covered :
    Covered (Baseline ∘ lift) (Delayed ∘ lift) (Trigger ∘ lift) initial := by
  constructor
  · intro r hr
    simp [initial] at hr
    rcases hr with rfl | rfl
    · exact ⟨false,k (liftBaseline false)⟩
    · exact ⟨true,fBase⟩
  · intro b
    cases b
    · exact ⟨positive,by simp [initial],k (liftBaseline false)⟩
    · exact ⟨negative,by simp [initial],fBase⟩

theorem retained_covered :
    Covered (Active ∘ lift) (Delayed ∘ lift) (Trigger ∘ lift) retainedPair := by
  constructor
  · intro r hr
    simp [retainedPair] at hr
    rcases hr with rfl | rfl
    · exact ⟨false,k keepActive⟩
    · exact ⟨true,f⟩
  · intro b
    cases b
    · exact ⟨positive,by simp [retainedPair],k keepActive⟩
    · exact ⟨excluded,by simp [retainedPair],f⟩

theorem extended_covered :
    Covered (Active ∘ machine) (Delayed ∘ machine) (Trigger ∘ machine) extended := by
  constructor
  · intro r hr
    simp [extended] at hr
    rcases hr with rfl | rfl | rfl
    · exact ⟨.keep,k keepActive⟩
    · exact ⟨.forget,f⟩
    · exact ⟨.immediate,i⟩
  · intro b
    cases b
    · exact ⟨positive,by simp [extended],k keepActive⟩
    · exact ⟨excluded,by simp [extended],f⟩
    · exact ⟨negative,by simp [extended],i⟩

theorem pair_consequence (j u : Bool) : review retainedPair j u ≠ .accept :=
  consequence_not_restriction retained_covered restrictedEntailment.2 j u

theorem delayed_decisions :
    review initial true true = .accept ∧ review retainedPair true true = .defer ∧
    review extended true true = .accept ∧ review extended false true = .defer ∧
    review extended true false = .defer := by decide

end QueueGate
#print axioms QueueGate.reach
#print axioms QueueGate.reachableFromReset
#print axioms QueueGate.reachableFull
#print axioms QueueGate.reachable
#print axioms QueueGate.initial_named
#print axioms QueueGate.retainedPair_named
#print axioms QueueGate.extended_named
#print axioms QueueGate.initial_covered
#print axioms QueueGate.retained_covered
#print axioms QueueGate.extended_covered
#print axioms QueueGate.pair_consequence
#print axioms QueueGate.delayed_decisions
#print axioms QueueGate.pendingAtCapacity
#print axioms QueueGate.impossibleAtReset
#print axioms QueueGate.joint_infeasible
#print axioms QueueGate.conditionalKeeps
#print axioms QueueGate.conditionalNotRestore
#print axioms QueueGate.refusalKeeps
