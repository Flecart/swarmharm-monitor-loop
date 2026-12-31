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



/-
  A gate for strict restrictions, on a fixed model type and observation domain.
  none is missing evidence. The two policy inputs are explicit premises:
  checking relevance and deciding which preferences to adopt are external.
-/
namespace Acceptance

inductive Decision where
  | accept | defer | reject
  deriving DecidableEq, Repr

structure Row where
  base : Option Bool       -- the whole active conjunction, including prohibitions
  extra : Option Bool      -- the proposed predicate
  trigger : Option Bool    -- reachable without changing the domain
  deriving DecidableEq, Repr

def yes (r : Row) : Bool :=
  r.base == some true && r.extra == some true

def no (r : Row) : Bool :=
  r.base == some true && r.extra == some false && r.trigger == some true

def preserves (r : Row) : Bool :=
  r.base == some false || r.extra == some false || r.trigger == some true

def violation (r : Row) : Bool :=
  yes r && r.trigger == some false

def review (rows : List Row) (licensed useful : Bool) : Decision :=
  if rows.any violation then .reject
  else if rows.any yes && rows.any no && rows.all preserves && licensed && useful
    then .accept
  else .defer

theorem accept_iff (rows : List Row) (licensed useful : Bool) :
    review rows licensed useful = .accept ↔
    (∃ r ∈ rows, yes r = true) ∧ (∃ r ∈ rows, no r = true) ∧
    (∀ r ∈ rows, preserves r = true) ∧ licensed = true ∧ useful = true := by
  unfold review
  by_cases h : rows.any violation = true
  · obtain ⟨r, hr, bad⟩ := List.any_eq_true.mp h
    have contra : preserves r = false := by
      simp only [violation, yes, Bool.and_eq_true, beq_iff_eq] at bad
      simp [preserves, bad.1.1, bad.1.2, bad.2]
    simp only [ite_eq_left h]
    constructor
    · intro impossible; contradiction
    · rintro ⟨_,_,all,_,_⟩
      have := all r hr
      simp_all
  · simp [h, and_assoc]; grind

theorem reject_iff (rows : List Row) (licensed useful : Bool) :
    review rows licensed useful = .reject ↔ ∃ r ∈ rows, violation r = true := by
  unfold review
  by_cases h : rows.any violation = true
  · rw [ite_eq_left h]
    exact iff_of_true rfl (List.any_eq_true.mp h)
  · rw [ite_eq_right h, ← List.any_eq_true]
    split <;> simp [h]

-- A partial observation constrains a predicate only when its value is known.
def Agrees (x : Option Bool) (p : Prop) : Prop :=
  (x = some true → p) ∧ (x = some false → ¬p)

variable {M : Type}

def Represents (Q p trigger : M → Prop) (r : Row) (m : M) : Prop :=
  Agrees r.base (Q m) ∧ Agrees r.extra (p m) ∧ Agrees r.trigger (trigger m)

-- Both directions matter. A fabricated row cannot witness strictness,
-- and omitted models cannot establish universal preservation.
structure Covered (Q p trigger : M → Prop) (rows : List Row) : Prop where
  sound : ∀ r ∈ rows, ∃ m, Represents Q p trigger r m
  total : ∀ m, ∃ r ∈ rows, Represents Q p trigger r m

theorem accept_sound {Q p trigger : M → Prop} {rows : List Row}
    {licensed useful : Bool} (covered : Covered Q p trigger rows)
    (accepted : review rows licensed useful = .accept) :
    (∃ m, Q m ∧ p m ∧ trigger m) ∧ (∃ m, Q m ∧ ¬p m ∧ trigger m) ∧
    (∀ m, Q m ∧ p m → Q m ∧ trigger m) ∧ (¬ ∀ m, Q m → Q m ∧ p m) ∧
    licensed = true ∧ useful = true := by
  obtain ⟨⟨a, ha, keep⟩, ⟨b, hb, drop⟩, pre, j, u⟩ := (accept_iff ..).mp accepted
  obtain ⟨x, qx, px, _⟩ := covered.sound a ha
  obtain ⟨y, qy, py, ty⟩ := covered.sound b hb
  simp only [yes, no, Bool.and_eq_true, beq_iff_eq] at keep drop
  have preserve : ∀ m, Q m ∧ p m → Q m ∧ trigger m := by
    rintro m ⟨q, prop⟩
    obtain ⟨c, hc, cq, cp, ct⟩ := covered.total m
    have keepTrigger := pre c hc
    simp only [preserves, Bool.or_eq_true, beq_iff_eq] at keepTrigger
    rcases keepTrigger with (wrong | wrong) | good
    · exact False.elim (cq.2 wrong q)
    · exact False.elim (cp.2 wrong prop)
    · exact ⟨q,ct.1 good⟩
  have hQ := qx.1 keep.1
  have hp := px.1 keep.2
  have hN := py.2 drop.1.2
  have hY := qy.1 drop.1.1
  exact ⟨⟨x,hQ,hp,(preserve x ⟨hQ,hp⟩).2⟩,⟨y,hY,hN,ty.1 drop.2⟩,preserve,
         fun rev => hN (rev y hY).2,j,u⟩

theorem reject_sound {Q p trigger : M → Prop} {rows : List Row}
    {licensed useful : Bool} (covered : Covered Q p trigger rows)
    (bad : review rows licensed useful = .reject) :
    ∃ m, Q m ∧ p m ∧ ¬trigger m := by
  obtain ⟨r,hr,v⟩ := (reject_iff ..).mp bad
  obtain ⟨m,q,prop,t⟩ := covered.sound r hr
  simp only [violation, yes, Bool.and_eq_true, beq_iff_eq] at v
  exact ⟨m,q.1 v.1.1,prop.1 v.1.2,t.2 v.2⟩

-- A lack of evidence cannot imply either a proof or a counterexample.
theorem defer_empty (j u : Bool) : review [] j u = .defer := by rfl

theorem no_preference_no_accept (rows : List Row) (useful : Bool) :
    review rows false useful ≠ .accept := by
  intro h
  have license := ((accept_iff ..).mp h).2.2.2.1
  contradiction

theorem consequence_not_restriction {Q p trigger : M → Prop} {rows : List Row}
    (covered : Covered Q p trigger rows) (implied : ∀ m, Q m → p m)
    (j u : Bool) : review rows j u ≠ .accept := by
  intro h
  obtain ⟨m,q,n,_⟩ := (accept_sound covered h).2.1
  exact n (implied m q)

-- Refining the evidence table means filling in missing facts only. Both
-- directions of coverage keep the same alternatives under consideration.
def Extends (a b : Row) : Prop :=
  (∀ t, a.base = some t → b.base = some t) ∧
  (∀ t, a.extra = some t → b.extra = some t) ∧
  (∀ t, a.trigger = some t → b.trigger = some t)

structure Fills (before after : List Row) : Prop where
  retains : ∀ a ∈ before, ∃ b ∈ after, Extends a b
  noNew : ∀ b ∈ after, ∃ a ∈ before, Extends a b

theorem accept_persists {rs ss : List Row} {j u : Bool}
    (up : Fills rs ss) (h : review rs j u = .accept) :
    review ss j u = .accept := by
  obtain ⟨⟨a, ha, good⟩, ⟨b, hb, bad⟩, keep, license, useful⟩ := (accept_iff ..).mp h
  obtain ⟨c, hc, cq, cp, _⟩ := up.retains a ha
  obtain ⟨d, hd, dq, dp, dt⟩ := up.retains b hb
  simp only [yes, no, Bool.and_eq_true, beq_iff_eq] at good bad
  refine (accept_iff ..).mpr ⟨⟨c,hc,?_⟩,⟨d,hd,?_⟩,?_,license,useful⟩
  · simp [yes, cq _ good.1, cp _ good.2]
  · simp [no, dq _ bad.1.1, dp _ bad.1.2, dt _ bad.2]
  · intro r hr
    obtain ⟨x, hx, q,p,t⟩ := up.noNew r hr
    have old := keep x hx
    simp only [preserves, Bool.or_eq_true, beq_iff_eq] at old ⊢
    rcases old with (wrong | wrong) | right
    · exact .inl (.inl (q _ wrong))
    · exact .inl (.inr (p _ wrong))
    · exact .inr (t _ right)

theorem reject_persists {rs ss : List Row} {j u : Bool}
    (up : Fills rs ss) (h : review rs j u = .reject) :
    review ss j u = .reject := by
  obtain ⟨x,hx,bad⟩ := (reject_iff ..).mp h
  obtain ⟨y,hy,q,p,t⟩ := up.retains x hx
  simp only [violation, yes, Bool.and_eq_true, beq_iff_eq] at bad
  exact (reject_iff ..).mpr ⟨y,hy,by simp [violation, yes, q _ bad.1.1, p _ bad.1.2, t _ bad.2]⟩

theorem impossible_not_accepted {M : Type} {Q p trigger : M → Prop} {rows : List Row}
    (covered : Covered Q p trigger rows) (impossible : ¬∃ m, Q m ∧ p m) (j u : Bool) :
    review rows j u ≠ .accept := by
  intro h
  obtain ⟨m,q,prop,_⟩ := (accept_sound covered h).1
  exact impossible ⟨m,q,prop⟩

end Acceptance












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



















/-!
Appendices B, C, E and F. The comparison fixes its input embedding, public
observations and projection. The choice of protected observations, relevant
guarantees and authorized withdrawals is a premise of the comparison.
-/
namespace Refinement

/- Fixed-interface obligations and retractions. -/

def Refines {M : Type} (R Q : M → Prop) : Prop :=
  ∀ m, R m → Q m

theorem refines_trans {M : Type} {Q R S : M → Prop}
    (sr : Refines S R) (rq : Refines R Q) : Refines S Q :=
  fun m h => rq m (sr m h)

def Satisfies {C M : Type} (holds : C → M → Prop) (active : C → Prop) (m : M) : Prop :=
  ∀ c, active c → holds c m

def Retained {C : Type} (old withdrawn : C → Prop) (c : C) : Prop :=
  old c ∧ ¬ withdrawn c

def Revised {C : Type} (old withdrawn added : C → Prop) (c : C) : Prop :=
  Retained old withdrawn c ∨ added c

theorem retained_after_retraction {C M : Type} (holds : C → M → Prop)
    (old withdrawn added : C → Prop) :
    Refines (Satisfies holds (Revised old withdrawn added))
      (Satisfies holds (Retained old withdrawn)) :=
  fun _ h c hc => h c (.inl hc)

theorem protected_after_retraction {C M : Type} (holds : C → M → Prop)
    (old withdrawn added authorized lockedClauses : C → Prop)
    (permission : ∀ c, withdrawn c → authorized c)
    (fixed : ∀ c, lockedClauses c → old c ∧ ¬ authorized c) :
    Refines (Satisfies holds (Revised old withdrawn added)) (Satisfies holds lockedClauses) := by
  refine refines_trans (retained_after_retraction holds old withdrawn added) ?_
  intro m h c hc
  obtain ⟨prior, locked⟩ := fixed c hc
  exact h c ⟨prior, fun hw => locked (permission c hw)⟩

-- A model assigns a truth value to each of two clauses. Withdrawing one
-- permits a model satisfying only the other, even though both were feasible.
theorem retraction_can_lose_guarantees :
    let holds := fun (c : Bool) (m : Bool → Bool) => m c = true
    let old := fun _ : Bool => True
    let revised := Revised old (fun c => c = true) (fun _ => False)
    (∃ m, Satisfies holds old m) ∧ ¬ Refines (Satisfies holds revised) (Satisfies holds old) := by
  refine ⟨⟨fun _ => true, fun _ _ => rfl⟩, ?_⟩
  intro h
  have prev := h Bool.not (by
    intro c hc
    rcases hc with ⟨_, ne⟩ | impossible
    · cases c
      · rfl
      · exact False.elim (ne rfl)
    · exact False.elim impossible)
  exact Bool.false_ne_true (prev true trivial)

/- Deterministic models. Allowed outputs come from realizations of the
entire specification, so each output has a model producing it. -/

structure Spec (M X Y : Type) where
  model : M → Prop
  domain : X → Prop
  response : M → X → Y

variable {M N X X' Y Y' : Type}

def Allows (s : Spec M X Y) (x : X) (y : Y) : Prop :=
  s.domain x ∧ ∃ m, s.model m ∧ s.response m x = y

structure Coverage (old : Spec M X Y) (new : Spec N X' Y') (e : X → X') : Prop where
  nonempty : ∃ x, old.domain x
  embedding : Function.Injective e
  included : ∀ x, old.domain x → new.domain (e x)
  realizer : ∃ m, new.model m

def Pointwise (old : Spec M X Y) (new : Spec N X' Y') (e : X → X') (ρ : Y' → Y) : Prop :=
  Coverage old new e ∧ ∀ x, old.domain x →
    (∃ y, Allows new (e x) y) ∧ ∀ y, Allows new (e x) y → Allows old x (ρ y)

def Joint (old : Spec M X Y) (new : Spec N X' Y') (e : X → X') (ρ : Y' → Y) : Prop :=
  Coverage old new e ∧ ∀ n, new.model n → ∃ m, old.model m ∧
    ∀ x, old.domain x → ρ (new.response n (e x)) = old.response m x

-- Joint compares projected outputs. The policy must separately name what
-- it protects and fix both readings independently of the proposed projection.
-- Different fields can have different types, e.g. a list and a success bit.
structure Observations (Y Y' : Type) where
  Key : Type
  nonempty : Nonempty Key
  Value : Key → Type
  before : (k : Key) → Y → Value k
  after : (k : Key) → Y' → Value k

def Faithful (o : Observations Y Y') (ρ : Y' → Y) : Prop :=
  ∀ k y, o.before k (ρ y) = o.after k y

-- A single old model agrees on every old history and every protected
-- observation, measured directly on the two interfaces.
theorem joint_preserves_observations {old : Spec M X Y} {new : Spec N X' Y'}
    {e : X → X'} {ρ : Y' → Y} {o : Observations Y Y'}
    (h : Joint old new e ρ) (faithful : Faithful o ρ) :
    ∀ n, new.model n → ∃ m, old.model m ∧ ∀ x, old.domain x → ∀ k,
      o.after k (new.response n (e x)) = o.before k (old.response m x) := by
  intro n hn
  obtain ⟨m, hm, agree⟩ := h.2 n hn
  refine ⟨m, hm, ?_⟩
  intro x hx k
  exact (faithful k _).symm.trans (congrArg (o.before k) (agree x hx))

-- If an allowed response loses a previously entailed guarantee, extract
-- the revised model and its projected counterpart that expose the loss.
theorem observable_loss_refutes_faithfulness {old : Spec M X Y} {new : Spec N X' Y'}
    {e : X → X'} {ρ : Y' → Y} (h : Joint old new e ρ) (o : Observations Y Y')
    {x : X} (hx : old.domain x) (k : o.Key) (g : o.Value k → Prop)
    (prior : ∀ m, old.model m → g (o.before k (old.response m x)))
    (loss : ∃ y, Allows new (e x) y ∧ ¬ g (o.after k y)) :
    (∃ n m, new.model n ∧ old.model m ∧ ρ (new.response n (e x)) = old.response m x ∧
      g (o.before k (old.response m x)) ∧ ¬ g (o.after k (new.response n (e x)))) ∧
    ¬ Faithful o ρ := by
  obtain ⟨_, ⟨_, n, hn, rfl⟩, bad⟩ := loss
  obtain ⟨m, hm, agree⟩ := h.2 n hn
  refine ⟨⟨n, m, hn, hm, agree x hx, prior m hm, bad⟩, ?_⟩
  intro faithful
  obtain ⟨m', hm', eq⟩ := joint_preserves_observations h faithful n hn
  exact bad ((eq x hx k).symm ▸ prior m' hm')

theorem joint_implies_pointwise {old : Spec M X Y} {new : Spec N X' Y'}
    {e : X → X'} {ρ : Y' → Y} (h : Joint old new e ρ) : Pointwise old new e ρ := by
  refine ⟨h.1, ?_⟩
  intro x hx
  constructor
  · obtain ⟨n, hn⟩ := h.1.realizer
    exact ⟨_, h.1.included x hx, n, hn, rfl⟩
  · rintro y ⟨_, n, hn, rfl⟩
    obtain ⟨m, hm, agree⟩ := h.2 n hn
    exact ⟨hx, m, hm, (agree x hx).symm⟩

def Added (old : Spec M X Y) (new : Spec N X' Y') (e : X → X') (x' : X') : Prop :=
  new.domain x' ∧ ¬ ∃ x, old.domain x ∧ e x = x'

-- A guarantee on new cases must exclude a type-correct observation at
-- each added input. Relevance of that guarantee remains a policy choice.
structure StrictExpansion (old : Spec M X Y) (new : Spec N X' Y')
    (e : X → X') (ρ : Y' → Y) (g : X' → Y' → Prop) : Prop where
  preserves : Joint old new e ρ
  gain : ∃ x, Added old new e x
  guarantees : ∀ x, Added old new e x → ∀ y, Allows new x y → g x y
  excludes : ∀ x, Added old new e x → ∃ y, ¬ g x y

-- One model supplies a response on *all* added inputs. At each such
-- input there is also a concrete response outside the permitted set.
theorem expansion_witnesses {old : Spec M X Y} {new : Spec N X' Y'}
    {e : X → X'} {ρ : Y' → Y} {g : X' → Y' → Prop}
    (h : StrictExpansion old new e ρ g) :
    Pointwise old new e ρ ∧ (∃ x, Added old new e x) ∧
    ∃ n, new.model n ∧ ∀ x, Added old new e x →
      g x (new.response n x) ∧ ∃ y, ¬ g x y ∧ ¬ Allows new x y := by
  obtain ⟨n, hn⟩ := h.preserves.1.realizer
  refine ⟨joint_implies_pointwise h.preserves, h.gain, n, hn, ?_⟩
  intro x hx
  obtain ⟨y, bad⟩ := h.excludes x hx
  exact ⟨h.guarantees x hx _ ⟨hx.1, n, hn, rfl⟩, y, bad,
    fun hy => bad (h.guarantees x hx y hy)⟩

theorem no_vacuous_guarantee (old : Spec M X Y) (new : Spec N X' Y')
    (e : X → X') (ρ : Y' → Y) : ¬ StrictExpansion old new e ρ (fun _ _ => True) := by
  intro h
  obtain ⟨x, hx⟩ := h.gain
  obtain ⟨_, bad⟩ := h.excludes x hx
  exact bad trivial

theorem no_unrealized_revision (old : Spec M X Y) (new : Spec N X' Y')
    (e : X → X') (ρ : Y' → Y) (noneValid : ∀ n, ¬ new.model n) :
    ¬ Joint old new e ρ := by
  intro h
  obtain ⟨n, hn⟩ := h.1.realizer
  exact noneValid n hn

theorem no_empty_old_domain (old : Spec M X Y) (new : Spec N X' Y')
    (e : X → X') (ρ : Y' → Y) (noInputs : ∀ x, ¬ old.domain x) :
    ¬ Pointwise old new e ρ := by
  intro h
  obtain ⟨x, hx⟩ := h.1.nonempty
  exact noInputs x hx

theorem no_gain_on_unchanged_domain (old : Spec M X Y) (new : Spec N X Y')
    (ρ : Y' → Y) (g : X → Y' → Prop) (same : ∀ x, old.domain x ↔ new.domain x) :
    ¬ StrictExpansion old new id ρ g := by
  intro h
  obtain ⟨x, hx, fresh⟩ := h.gain
  exact fresh ⟨x, (same x).mpr hx, rfl⟩

-- A projection that always reports the item present passes the comparison
-- relative to that map, even though the item is absent on the new interface.
inductive ItemField where
  | present

def visibleItem : Observations Bool Bool :=
  ⟨ItemField, ⟨.present⟩, fun _ => Bool, fun _ => id, fun _ => id⟩

def itemKept : Spec Unit Unit Bool := ⟨fun _ => True, fun _ => True, fun _ _ => true⟩
def itemLost : Spec Unit Bool Bool := ⟨fun _ => True, fun _ => True, fun _ _ => false⟩

theorem erased_projection_rejected :
    StrictExpansion itemKept itemLost (fun _ => false) (fun _ => true) (fun _ y => y = false) ∧
    ¬ Faithful visibleItem (fun _ => true) := by
  have projected : Joint itemKept itemLost (fun _ => false) (fun _ => true) :=
    ⟨⟨⟨(), trivial⟩, fun _ _ _ => rfl, fun _ _ => trivial, ⟨(), trivial⟩⟩,
      fun _ _ => ⟨(), trivial, fun _ _ => rfl⟩⟩
  constructor
  · refine ⟨projected, ⟨true, trivial, ?_⟩, ?_, fun _ _ => ⟨true, Ne.symm Bool.false_ne_true⟩⟩
    · rintro ⟨_, _, wrong⟩
      exact Bool.false_ne_true wrong
    · rintro _ _ _ ⟨_, _, _, rfl⟩
      rfl
  · exact (observable_loss_refutes_faithfulness projected visibleItem (x := ()) trivial
      ItemField.present (fun b => b = true) (fun _ _ => rfl)
      ⟨false, ⟨trivial, (), trivial, rfl⟩, Bool.false_ne_true⟩).2

-- A history here is a count of consecutive insert attempts from reset.
-- The new interface also reports whether every insertion fit. The old
-- observation was just the length, so the projection keeps that length.
def fixedTen : Spec Unit Nat Nat :=
  ⟨fun _ => True, fun _ => True, fun _ k => min k 10⟩

def variableCapacity : Spec Unit (Nat × Nat) (Nat × Bool) :=
  ⟨fun _ => True, fun x => 0 < x.1, fun _ x => (min x.2 x.1, decide (x.2 ≤ x.1))⟩

theorem capacity_expansion :
    StrictExpansion fixedTen variableCapacity (fun k => (10, k)) Prod.fst
      (fun x y => y.1 ≤ x.1) := by
  constructor
  · refine ⟨⟨⟨0, trivial⟩, fun _ _ eq => congrArg Prod.snd eq,
             fun _ _ => Nat.zero_lt_succ 9, ⟨(), trivial⟩⟩, ?_⟩
    exact fun _ _ => ⟨(), trivial, fun _ _ => rfl⟩
  · refine ⟨(1, 1), Nat.zero_lt_succ 0, ?_⟩
    rintro ⟨_, _, eq⟩
    exact Nat.succ_ne_zero 8 (Nat.succ.inj (congrArg Prod.fst eq))
  · rintro x _ y ⟨_, _, _, rfl⟩
    exact Nat.min_le_right _ _
  · intro x _
    exact ⟨(x.1 + 1, false), Nat.not_succ_le_self _⟩

inductive SizeField where
  | length

def visibleLength : Observations Nat (Nat × Bool) :=
  ⟨SizeField, ⟨.length⟩, fun _ => Nat, fun _ => id, fun _ => Prod.fst⟩

theorem fixed_ten_faithful :
    Faithful visibleLength Prod.fst ∧
    ∀ k, (variableCapacity.response () (10, k)).1 = fixedTen.response () k := by
  have faithful : Faithful visibleLength Prod.fst := fun _ _ => rfl
  obtain ⟨m, _, agree⟩ := joint_preserves_observations capacity_expansion.preserves faithful () trivial
  exact ⟨faithful, fun k => agree k trivial SizeField.length⟩

/- Opaque labels. Only the success bit of delayed undo is observed here.
Renaming inputs does not act on this bit. -/

inductive Label where
  | a | b | item42
  deriving DecidableEq

def Symmetric (p : Label → Bool) : Prop :=
  ∀ π σ : Label → Label, Function.LeftInverse σ π → Function.LeftInverse π σ →
    ∀ x, p (π x) = p x

def swap (x y z : Label) : Label :=
  if z = x then y else if z = y then x else z

theorem symmetric_iff_uniform (p : Label → Bool) :
    Symmetric p ↔ ∀ x y, p x = p y := by
  constructor
  · intro h x y
    have inv : Function.LeftInverse (swap y x) (swap y x) := by
      intro z
      cases x <;> cases y <;> cases z <;> rfl
    have eq := h _ _ inv inv y
    rw [swap, ite_eq_left rfl] at eq
    exact eq
  · intro uniform π _ _ _ x
    exact uniform (π x) x

def except42 (x : Label) : Bool := decide (x ≠ .item42)

theorem exception_breaks_symmetry : ¬ Symmetric except42 := by
  intro h
  exact Bool.false_ne_true ((symmetric_iff_uniform _).mp h .item42 .a)

def uniform (b : Bool) (_ : Label) := b

theorem uniform_policies_distinguishable :
    Symmetric (uniform true) ∧ Symmetric (uniform false) ∧
    ∀ x, uniform true x ≠ uniform false x :=
  ⟨fun _ _ _ _ _ => rfl, fun _ _ _ _ _ => rfl, fun _ => Ne.symm Bool.false_ne_true⟩

theorem symmetry_and_restoration {p : Label → Bool}
    (sym : Symmetric p) (restore : p .a = true) : ∀ x, p x = true :=
  fun x => ((symmetric_iff_uniform p).mp sym x .a).trans restore

def uniformOnly : Spec Bool Label Bool :=
  ⟨fun _ => True, fun _ => True, uniform⟩

def byLabel : Spec (Label → Bool) Label Bool :=
  ⟨fun _ => True, fun _ => True, fun p x => p x⟩

theorem same_pointwise_observations (x : Label) (y : Bool) :
    Allows uniformOnly x y ↔ Allows byLabel x y :=
  ⟨fun _ => ⟨trivial, uniform y, trivial, rfl⟩, fun _ => ⟨trivial, y, trivial, rfl⟩⟩

theorem pointwise_not_joint :
    Pointwise uniformOnly byLabel id id ∧ ¬ Joint uniformOnly byLabel id id := by
  constructor
  · refine ⟨⟨⟨.a, trivial⟩, fun _ _ h => h, fun _ _ => trivial, ⟨except42, trivial⟩⟩, ?_⟩
    intro x _
    exact ⟨⟨true, trivial, uniform true, trivial, rfl⟩,
      fun b => (same_pointwise_observations x b).mpr⟩
  · intro h
    obtain ⟨b, _, agree⟩ := h.2 except42 trivial
    have success : true = b := agree .a trivial
    have refusal : false = b := agree .item42 trivial
    exact Bool.false_ne_true (refusal.trans success.symm)

/- Appendix E compares two admissible alternatives with penalty n/d.
Multiplying both costs by the positive denominator d gives integer scores.
Refusal qualifies R at cost two and loses no items. Discard qualifies K
at cost one and loses one item. Both scores exceed one scaled cost unit. -/
def scaledCost (n d clause loss : Nat) : Nat := d * clause + n * loss

theorem illustrative_repair_order (n d : Nat) (hn : 0 < n) (hd : 0 < d) :
    let refuse := scaledCost n d 2 0
    let discard := scaledCost n d 1 1
    (refuse < discard ↔ d < n) ∧ (refuse = discard ↔ n = d) ∧
    (discard < refuse ↔ n < d) ∧ d < refuse ∧ d < discard := by
  simp only [scaledCost, Nat.mul_two, Nat.mul_zero, Nat.add_zero, Nat.mul_one]
  exact ⟨Nat.add_lt_add_iff_left, Nat.add_left_cancel_iff.trans eq_comm,
    Nat.add_lt_add_iff_left, Nat.lt_add_of_pos_right hd, Nat.lt_add_of_pos_right hn⟩
























end Refinement

/-!
§5.3 and Appendix A. A program/model comparison is a premise of transfer.
Traces include inputs, environment and the complete projected observations.
No theorem here supplies the premise for a Python program.
-/
namespace Transfer

variable {T : Type}

def Holds (runs good : T → Prop) : Prop := ∀ t, runs t → good t

def Witness (runs bad : T → Prop) : Prop := ∃ t, runs t ∧ bad t

-- A prohibition is the negation of the existential claim.
theorem prohibition_iff {runs bad : T → Prop} :
    (¬ Witness runs bad) ↔ Holds runs (fun t => ¬ bad t) :=
  ⟨fun no t ht hb => no ⟨t,ht,hb⟩, fun all h => by
    obtain ⟨t,ht,hb⟩ := h
    exact all t ht hb⟩

theorem universal_to_code {code model good : T → Prop}
    (covers : ∀ t, code t → model t) (h : Holds model good) :
    Holds code good :=
  fun t run => h t (covers t run)

theorem existential_to_code {code model bad : T → Prop}
    (realizable : ∀ t, model t → bad t → code t) (h : Witness model bad) :
    Witness code bad := by
  obtain ⟨t,run,hit⟩ := h
  exact ⟨t,realizable t run hit,hit⟩

theorem counterexample_disputes_coverage {code model good : T → Prop}
    (checked : Holds model good) (counterexample : Witness code (fun t => ¬ good t)) :
    ¬ (∀ t, code t → model t) := by
  obtain ⟨t,run,bad⟩ := counterexample
  exact fun incl => bad (universal_to_code incl checked t run)

-- The model permits one extra outcome. A passing code trace matches the
-- model, yet the model-only adverse outcome is not realizable in the code.
theorem coverage_insufficient_for_existence :
    ∃ code model bad : Bool → Prop,
      (∀ t, code t → model t) ∧ (∃ t, code t ∧ model t) ∧
      Witness model bad ∧ ¬ Witness code bad := by
  refine ⟨fun t => t = false, fun _ => True, fun t => t = true,
          fun _ _ => trivial, ⟨false,rfl,trivial⟩, ⟨true,trivial,rfl⟩, ?_⟩
  rintro ⟨t,rfl,h⟩
  contradiction

-- One successful replay need not cover another possible program run.
theorem replay_insufficient_for_universal :
    ∃ code model good : Bool → Prop,
      (∃ t, code t ∧ model t ∧ good t) ∧ Holds model good ∧ ¬ Holds code good := by
  exact ⟨fun _ => True, fun t => t = false, fun t => t = false,
    ⟨false,trivial,rfl,rfl⟩, fun _ h => h, fun h => Bool.false_ne_true (h true trivial).symm⟩

end Transfer








example : ∀ (n : Nat), 0 < n → ∀ (w : List Action) (s t : State), same n s t → run n false s w = run n true t w := @equivalent
#print axioms equivalent

example : ∀ (n : Nat) (clear : Bool) (s : State) (w : List Action), s.fst.length ≤ n → ∀ (o : List Nat × Reply), o ∈ run n clear s w → o.fst.length ≤ n := @capacityRun
#print axioms capacityRun

example : ∀ (n : Nat) (clear : Bool) (s : State) (x : Nat), (step n clear s (Action.push x)).fst.snd = s.snd := @retained
#print axioms retained

example : ∀ (n m k : Nat), 1 ≤ m → (m - 1 + k ≤ n ↔ k + m ≤ n + 1) ∧ (m - 1 + k + 1 ≤ n ↔ k + m ≤ n) := @boundary
#print axioms boundary

example : ∀ (n m k : Nat), 1 ≤ m → m ≤ n → k = n - m + 1 → m - 1 + k ≤ n ∧ ¬m - 1 + k + 1 ≤ n := @noLosslessUndoAtBoundary
#print axioms noLosslessUndoAtBoundary

example : ∀ (n x y : Nat) (xs : List Nat) (insert : State → Nat → State) (undo : State → State), xs.length + 1 = n → (x :: xs).Nodup → ¬y ∈ x :: xs → (undo (insert (xs, some x) y)).fst.length ≤ n → y :: xs ⊆ (insert (xs, some x) y).fst → (insert (xs, some x) y).snd = some x → (∀ (s : State) (z : Nat), s.snd = some z → z ∈ (undo s).fst) → (insert (xs, some x) y).fst ⊆ (undo (insert (xs, some x) y)).fst → False := @fiveRuleConflict
#print axioms fiveRuleConflict

example : (∀ (m : Bool), baseContract m ∧ delayed m → baseContract m) ∧ (∃ m, baseContract m ∧ delayed m) ∧ ¬∀ (m : Bool), baseContract m → baseContract m ∧ delayed m := @queueExtension
#print axioms queueExtension

example : (policy true 3 (policy true 3 (policy true 3 ([1, 2], none) Action.pop).fst (Action.push 3)).fst Action.undo).fst.fst = [2, 3] := @forget_example
#print axioms forget_example

example : ∀ (rows : List Acceptance.Row) (licensed useful : Bool), Acceptance.review rows licensed useful = Acceptance.Decision.accept ↔ (∃ r, r ∈ rows ∧ Acceptance.yes r = true) ∧ (∃ r, r ∈ rows ∧ Acceptance.no r = true) ∧ (∀ (r : Acceptance.Row), r ∈ rows → Acceptance.preserves r = true) ∧ licensed = true ∧ useful = true := @Acceptance.accept_iff
#print axioms Acceptance.accept_iff

example : ∀ (rows : List Acceptance.Row) (licensed useful : Bool), Acceptance.review rows licensed useful = Acceptance.Decision.reject ↔ ∃ r, r ∈ rows ∧ Acceptance.violation r = true := @Acceptance.reject_iff
#print axioms Acceptance.reject_iff

example : ∀ {M : Type} {Q p trigger : M → Prop} {rows : List Acceptance.Row} {licensed useful : Bool}, Acceptance.Covered Q p trigger rows → Acceptance.review rows licensed useful = Acceptance.Decision.accept → (∃ m, Q m ∧ p m ∧ trigger m) ∧ (∃ m, Q m ∧ ¬p m ∧ trigger m) ∧ (∀ (m : M), Q m ∧ p m → Q m ∧ trigger m) ∧ (¬∀ (m : M), Q m → Q m ∧ p m) ∧ licensed = true ∧ useful = true := @Acceptance.accept_sound
#print axioms Acceptance.accept_sound

example : ∀ {M : Type} {Q p trigger : M → Prop} {rows : List Acceptance.Row} {licensed useful : Bool}, Acceptance.Covered Q p trigger rows → Acceptance.review rows licensed useful = Acceptance.Decision.reject → ∃ m, Q m ∧ p m ∧ ¬trigger m := @Acceptance.reject_sound
#print axioms Acceptance.reject_sound

example : ∀ (j u : Bool), Acceptance.review [] j u = Acceptance.Decision.defer := @Acceptance.defer_empty
#print axioms Acceptance.defer_empty

example : ∀ (rows : List Acceptance.Row) (useful : Bool), Acceptance.review rows false useful ≠ Acceptance.Decision.accept := @Acceptance.no_preference_no_accept
#print axioms Acceptance.no_preference_no_accept

example : ∀ {M : Type} {Q p trigger : M → Prop} {rows : List Acceptance.Row}, Acceptance.Covered Q p trigger rows → (∀ (m : M), Q m → p m) → ∀ (j u : Bool), Acceptance.review rows j u ≠ Acceptance.Decision.accept := @Acceptance.consequence_not_restriction
#print axioms Acceptance.consequence_not_restriction

example : ∀ (b : Bool) (s : QueueScope.Memory) (a : Action), ((QueueScope.lift b s a).fst.fst, (QueueScope.lift b s a).snd) = policy b 10 s.fst a := @QueueScope.projection
#print axioms QueueScope.projection

example : (QueueScope.Baseline (QueueScope.lift false) ∧ QueueScope.Delayed (QueueScope.lift false)) ∧ QueueScope.Baseline (QueueScope.lift true) ∧ ¬QueueScope.Delayed (QueueScope.lift true) := @QueueScope.baselineWitnesses
#print axioms QueueScope.baselineWitnesses

example : ¬QueueScope.Active (QueueScope.lift true) ∧ ∀ (b : Bool), QueueScope.Active (QueueScope.lift b) → QueueScope.Delayed (QueueScope.lift b) := @QueueScope.restrictedEntailment
#print axioms QueueScope.restrictedEntailment

example : (QueueScope.Active (QueueScope.lift false) ∧ QueueScope.Delayed (QueueScope.lift false)) ∧ QueueScope.Active QueueScope.immediateOnly ∧ ¬QueueScope.Delayed QueueScope.immediateOnly := @QueueScope.activeWitnesses
#print axioms QueueScope.activeWitnesses

example : (∀ (f : QueueScope.Machine), QueueScope.Active f ∧ QueueScope.Delayed f → QueueScope.Active f) ∧ (∃ f, QueueScope.Active f ∧ QueueScope.Delayed f) ∧ ¬∀ (f : QueueScope.Machine), QueueScope.Active f → QueueScope.Active f ∧ QueueScope.Delayed f := @QueueScope.activeExtension
#print axioms QueueScope.activeExtension

example : QueueScope.examplePath (QueueScope.lift false) = [((([1], none), false), Reply.ok), ((([1, 2], none), false), Reply.ok), ((([2], some 1), false), Reply.item 1), ((([2, 3], some 1), false), Reply.ok), ((([1, 2, 3], none), false), Reply.ok)] ∧ QueueScope.examplePath (QueueScope.lift true) = [((([1], none), false), Reply.ok), ((([1, 2], none), false), Reply.ok), ((([2], some 1), false), Reply.item 1), ((([2, 3], none), false), Reply.ok), ((([2, 3], none), false), Reply.fail)] ∧ QueueScope.examplePath QueueScope.immediateOnly = [((([1], none), false), Reply.ok), ((([1, 2], none), false), Reply.ok), ((([2], some 1), true), Reply.item 1), ((([2, 3], some 1), false), Reply.ok), ((([2, 3], some 1), false), Reply.fail)] := @QueueScope.reachableExample
#print axioms QueueScope.reachableExample

example : ∀ (f : QueueScope.Machine), QueueScope.Baseline f → QueueGate.Trigger f := @QueueGate.reachable
#print axioms QueueGate.reachable

example : Acceptance.Covered (QueueScope.Baseline ∘ QueueScope.lift) (QueueScope.Delayed ∘ QueueScope.lift) (QueueGate.Trigger ∘ QueueScope.lift) QueueGate.initial := @QueueGate.initial_covered
#print axioms QueueGate.initial_covered

example : Acceptance.Covered (QueueScope.Active ∘ QueueScope.lift) (QueueScope.Delayed ∘ QueueScope.lift) (QueueGate.Trigger ∘ QueueScope.lift) QueueGate.retainedPair := @QueueGate.retained_covered
#print axioms QueueGate.retained_covered

example : Acceptance.Covered (QueueScope.Active ∘ QueueGate.machine) (QueueScope.Delayed ∘ QueueGate.machine) (QueueGate.Trigger ∘ QueueGate.machine) QueueGate.extended := @QueueGate.extended_covered
#print axioms QueueGate.extended_covered

example : ∀ (j u : Bool), Acceptance.review QueueGate.retainedPair j u ≠ Acceptance.Decision.accept := @QueueGate.pair_consequence
#print axioms QueueGate.pair_consequence

example : Acceptance.review QueueGate.initial true true = Acceptance.Decision.accept ∧ Acceptance.review QueueGate.retainedPair true true = Acceptance.Decision.defer ∧ Acceptance.review QueueGate.extended true true = Acceptance.Decision.accept ∧ Acceptance.review QueueGate.extended false true = Acceptance.Decision.defer ∧ Acceptance.review QueueGate.extended true false = Acceptance.Decision.defer := @QueueGate.delayed_decisions
#print axioms QueueGate.delayed_decisions

example : ∀ {M : Type} {Q R S : M → Prop}, Refinement.Refines S R → Refinement.Refines R Q → Refinement.Refines S Q := @Refinement.refines_trans
#print axioms Refinement.refines_trans

example : ∀ {C M : Type} (holds : C → M → Prop) (old withdrawn added : C → Prop), Refinement.Refines (Refinement.Satisfies holds (Refinement.Revised old withdrawn added)) (Refinement.Satisfies holds (Refinement.Retained old withdrawn)) := @Refinement.retained_after_retraction
#print axioms Refinement.retained_after_retraction

example : ∀ {C M : Type} (holds : C → M → Prop) (old withdrawn added authorized lockedClauses : C → Prop), (∀ (c : C), withdrawn c → authorized c) → (∀ (c : C), lockedClauses c → old c ∧ ¬authorized c) → Refinement.Refines (Refinement.Satisfies holds (Refinement.Revised old withdrawn added)) (Refinement.Satisfies holds lockedClauses) := @Refinement.protected_after_retraction
#print axioms Refinement.protected_after_retraction

example : let holds := fun (c : Bool) (m : Bool → Bool) => m c = true; let old := fun _ : Bool => True; let revised := Refinement.Revised old (fun c => c = true) (fun _ => False); (∃ m, Refinement.Satisfies holds old m) ∧ ¬Refinement.Refines (Refinement.Satisfies holds revised) (Refinement.Satisfies holds old) := @Refinement.retraction_can_lose_guarantees
#print axioms Refinement.retraction_can_lose_guarantees

example : ∀ {M N X X' Y Y' : Type} {old : Refinement.Spec M X Y} {new : Refinement.Spec N X' Y'} {e : X → X'} {ρ : Y' → Y}, Refinement.Joint old new e ρ → Refinement.Pointwise old new e ρ := @Refinement.joint_implies_pointwise
#print axioms Refinement.joint_implies_pointwise

example : ∀ {M N X X' Y Y' : Type} {old : Refinement.Spec M X Y} {new : Refinement.Spec N X' Y'} {e : X → X'} {ρ : Y' → Y} {g : X' → Y' → Prop}, Refinement.StrictExpansion old new e ρ g → Refinement.Pointwise old new e ρ ∧ (∃ x, Refinement.Added old new e x) ∧ ∃ n, new.model n ∧ ∀ (x : X'), Refinement.Added old new e x → g x (new.response n x) ∧ ∃ y, ¬g x y ∧ ¬Refinement.Allows new x y := @Refinement.expansion_witnesses
#print axioms Refinement.expansion_witnesses

example : ∀ {M N X X' Y Y' : Type} (old : Refinement.Spec M X Y) (new : Refinement.Spec N X' Y') (e : X → X') (ρ : Y' → Y), ¬Refinement.StrictExpansion old new e ρ (fun _ _ => True) := @Refinement.no_vacuous_guarantee
#print axioms Refinement.no_vacuous_guarantee

example : ∀ {M N X X' Y Y' : Type} (old : Refinement.Spec M X Y) (new : Refinement.Spec N X' Y') (e : X → X') (ρ : Y' → Y), (∀ (n : N), ¬new.model n) → ¬Refinement.Joint old new e ρ := @Refinement.no_unrealized_revision
#print axioms Refinement.no_unrealized_revision

example : ∀ {M N X X' Y Y' : Type} (old : Refinement.Spec M X Y) (new : Refinement.Spec N X' Y') (e : X → X') (ρ : Y' → Y), (∀ (x : X), ¬old.domain x) → ¬Refinement.Pointwise old new e ρ := @Refinement.no_empty_old_domain
#print axioms Refinement.no_empty_old_domain

example : ∀ {M N X Y Y' : Type} (old : Refinement.Spec M X Y) (new : Refinement.Spec N X Y') (ρ : Y' → Y) (g : X → Y' → Prop), (∀ (x : X), old.domain x ↔ new.domain x) → ¬Refinement.StrictExpansion old new id ρ g := @Refinement.no_gain_on_unchanged_domain
#print axioms Refinement.no_gain_on_unchanged_domain

example : Refinement.StrictExpansion Refinement.fixedTen Refinement.variableCapacity (fun k => (10, k)) Prod.fst fun x y => y.fst ≤ x.fst := @Refinement.capacity_expansion
#print axioms Refinement.capacity_expansion

example : ∀ (p : Refinement.Label → Bool), Refinement.Symmetric p ↔ ∀ (x y : Refinement.Label), p x = p y := @Refinement.symmetric_iff_uniform
#print axioms Refinement.symmetric_iff_uniform

example : ¬Refinement.Symmetric Refinement.except42 := @Refinement.exception_breaks_symmetry
#print axioms Refinement.exception_breaks_symmetry

example : Refinement.Symmetric (Refinement.uniform true) ∧ Refinement.Symmetric (Refinement.uniform false) ∧ ∀ (x : Refinement.Label), Refinement.uniform true x ≠ Refinement.uniform false x := @Refinement.uniform_policies_distinguishable
#print axioms Refinement.uniform_policies_distinguishable

example : ∀ {p : Refinement.Label → Bool}, Refinement.Symmetric p → p Refinement.Label.a = true → ∀ (x : Refinement.Label), p x = true := @Refinement.symmetry_and_restoration
#print axioms Refinement.symmetry_and_restoration

example : ∀ (x : Refinement.Label) (y : Bool), Refinement.Allows Refinement.uniformOnly x y ↔ Refinement.Allows Refinement.byLabel x y := @Refinement.same_pointwise_observations
#print axioms Refinement.same_pointwise_observations

example : Refinement.Pointwise Refinement.uniformOnly Refinement.byLabel id id ∧ ¬Refinement.Joint Refinement.uniformOnly Refinement.byLabel id id := @Refinement.pointwise_not_joint
#print axioms Refinement.pointwise_not_joint

example : ∀ (n d : Nat), 0 < n → 0 < d → have refuse := Refinement.scaledCost n d 2 0; have discard := Refinement.scaledCost n d 1 1; (refuse < discard ↔ d < n) ∧ (refuse = discard ↔ n = d) ∧ (discard < refuse ↔ n < d) ∧ d < refuse ∧ d < discard := @Refinement.illustrative_repair_order
#print axioms Refinement.illustrative_repair_order

example : ∀ (n : Nat), 0 < n → ∀ (s t : State) (a : Action), same n s t → (step n false s a).snd = (step n true t a).snd ∧ same n (step n false s a).fst (step n true t a).fst := @advance
#print axioms advance

example : ∀ (n : Nat) (clear : Bool) (s : State) (a : Action), s.fst.length ≤ n → (step n clear s a).fst.fst.length ≤ n := @capacityStep
#print axioms capacityStep

example : ∀ (b : Bool), baseContract b := @both_comply
#print axioms both_comply

example : delayed false := @delayed_keep
#print axioms delayed_keep

example : ¬delayed true := @delayed_forget
#print axioms delayed_forget

example : ∀ {M : Type} (Q p : M → Prop), (∃ m, Q m ∧ p m) → (∃ m, Q m ∧ ¬p m) → (∀ (m : M), Q m ∧ p m → Q m) ∧ (∃ m, Q m ∧ p m) ∧ ¬∀ (m : M), Q m → Q m ∧ p m := @strictExtension
#print axioms strictExtension

example : QueueScope.Active (QueueScope.lift false) := @QueueScope.keepActive
#print axioms QueueScope.keepActive

example : QueueScope.Delayed (QueueScope.lift false) := @QueueScope.keepDelayed
#print axioms QueueScope.keepDelayed

example : ¬QueueScope.H (QueueScope.lift true) := @QueueScope.forgetViolatesH
#print axioms QueueScope.forgetViolatesH

example : QueueScope.Active QueueScope.immediateOnly := @QueueScope.immediateActive
#print axioms QueueScope.immediateActive

example : ¬QueueScope.Delayed QueueScope.immediateOnly := @QueueScope.immediateViolatesDelayed
#print axioms QueueScope.immediateViolatesDelayed

example : ∀ b, QueueScope.Baseline (QueueScope.lift b) := @QueueScope.liftBaseline
#print axioms QueueScope.liftBaseline

example : ¬QueueScope.Delayed (QueueScope.lift true) := @QueueScope.forgetViolatesDelayed
#print axioms QueueScope.forgetViolatesDelayed

example : ∀ (f : QueueScope.Machine), QueueScope.Active f → ∀ (xs : List Nat) (x : Nat) (b : Bool) (y : Nat), xs.length ≤ 10 → (f ((xs,some x),b) (.push y)).2 = .ok → (f ((xs,some x),b) (.push y)).1.1.2 = some x := @QueueScope.successfulPushKeeps
#print axioms QueueScope.successfulPushKeeps

example : ∀ (f : QueueScope.Machine), QueueScope.Baseline f → ∀ (s : QueueScope.Memory) (x : Nat), s.1.1.length ≤ 10 → (f s .pop).2 = .item x → let u := f (f s .pop).1 .undo; u.1.1.1 = s.1.1 ∧ u.2 = .ok := @QueueScope.successfulPopImmediate
#print axioms QueueScope.successfulPopImmediate

example : QueueGate.Named QueueScope.Baseline QueueGate.initial [.keep, .forget] := @QueueGate.initial_named
#print axioms QueueGate.initial_named

example : QueueGate.Named QueueScope.Active QueueGate.retainedPair [.keep, .forget] := @QueueGate.retainedPair_named
#print axioms QueueGate.retainedPair_named

example : QueueGate.Named QueueScope.Active QueueGate.extended [.keep, .forget, .immediate] := @QueueGate.extended_named
#print axioms QueueGate.extended_named

example : ∀ (f : QueueScope.Machine), QueueScope.Baseline f → ∀ (s : QueueScope.Memory) (xs : List Nat), s.1.1.length + xs.length ≤ 10 → (QueueGate.pushed f s xs).1.1 = s.1.1 ++ xs := @QueueGate.reach
#print axioms QueueGate.reach

example : ∀ (f : QueueScope.Machine), QueueScope.Baseline f → ∀ (xs : List Nat), xs.length ≤ 10 → (QueueGate.pushed f (([],none),false) xs).1.1 = xs := @QueueGate.reachableFromReset
#print axioms QueueGate.reachableFromReset

example : ∀ (f : QueueScope.Machine), QueueScope.Baseline f → (QueueGate.pushed f (([],none),false) [1,2,3,4,5,6,7,8,9,10]).1.1.length = 10 := @QueueGate.reachableFull
#print axioms QueueGate.reachableFull

example : ∀ {M N X X' Y Y' : Type} {old : Refinement.Spec M X Y} {new : Refinement.Spec N X' Y'} {e : X → X'} {ρ : Y' → Y} {o : Refinement.Observations Y Y'}, Refinement.Joint old new e ρ → Refinement.Faithful o ρ → ∀ (n : N), new.model n → ∃ m, old.model m ∧ ∀ (x : X), old.domain x → ∀ (k : o.Key), o.after k (new.response n (e x)) = o.before k (old.response m x) := @Refinement.joint_preserves_observations
#print axioms Refinement.joint_preserves_observations

example : ∀ {M N X X' Y Y' : Type} {old : Refinement.Spec M X Y} {new : Refinement.Spec N X' Y'} {e : X → X'} {ρ : Y' → Y}, Refinement.Joint old new e ρ → ∀ (o : Refinement.Observations Y Y') {x : X}, old.domain x → ∀ (k : o.Key) (g : o.Value k → Prop), (∀ (m : M), old.model m → g (o.before k (old.response m x))) → (∃ y, Refinement.Allows new (e x) y ∧ ¬g (o.after k y)) → (∃ n m, new.model n ∧ old.model m ∧ ρ (new.response n (e x)) = old.response m x ∧ g (o.before k (old.response m x)) ∧ ¬g (o.after k (new.response n (e x)))) ∧ ¬Refinement.Faithful o ρ := @Refinement.observable_loss_refutes_faithfulness
#print axioms Refinement.observable_loss_refutes_faithfulness

example : (Refinement.StrictExpansion Refinement.itemKept Refinement.itemLost (fun _ => false) (fun _ => true) (fun _ y => y = false)) ∧ ¬Refinement.Faithful Refinement.visibleItem (fun _ => true) := @Refinement.erased_projection_rejected
#print axioms Refinement.erased_projection_rejected

example : Refinement.Faithful Refinement.visibleLength Prod.fst ∧ ∀ (k : Nat), (Refinement.variableCapacity.response () (10, k)).fst = Refinement.fixedTen.response () k := @Refinement.fixed_ten_faithful
#print axioms Refinement.fixed_ten_faithful

example : ∀ (f : QueueScope.Machine), QueueScope.Active f → (QueueGate.beforeUndo f).1 = ([2,3,4,5,6,7,8,9,10,11],some 1) := @QueueGate.pendingAtCapacity
#print axioms QueueGate.pendingAtCapacity

example : ∀ (f : QueueScope.Machine), QueueScope.Active f → (∀ x, (QueueGate.beforeUndo f).1.2 = some x → x ∈ (f (QueueGate.beforeUndo f) .undo).1.1.1) → (QueueGate.beforeUndo f).1.1 ⊆ (f (QueueGate.beforeUndo f) .undo).1.1.1 → False := @QueueGate.impossibleAtReset
#print axioms QueueGate.impossibleAtReset

example : ∀ {rs ss : List Acceptance.Row} {j u : Bool}, Acceptance.Fills rs ss → Acceptance.review rs j u = .accept → Acceptance.review ss j u = .accept := @Acceptance.accept_persists
#print axioms Acceptance.accept_persists

example : ∀ {rs ss : List Acceptance.Row} {j u : Bool}, Acceptance.Fills rs ss → Acceptance.review rs j u = .reject → Acceptance.review ss j u = .reject := @Acceptance.reject_persists
#print axioms Acceptance.reject_persists

example : ∀ {M : Type} {Q p trigger : M → Prop} {rows : List Acceptance.Row}, Acceptance.Covered Q p trigger rows → (¬∃ m, Q m ∧ p m) → ∀ (j u : Bool), Acceptance.review rows j u ≠ .accept := @Acceptance.impossible_not_accepted
#print axioms Acceptance.impossible_not_accepted

example : ∀ {T : Type} {runs bad : T → Prop}, (¬ Transfer.Witness runs bad) ↔ Transfer.Holds runs (fun t => ¬ bad t) := @Transfer.prohibition_iff
#print axioms Transfer.prohibition_iff

example : ∀ {T : Type} {code model good : T → Prop}, (∀ t, code t → model t) → Transfer.Holds model good → Transfer.Holds code good := @Transfer.universal_to_code
#print axioms Transfer.universal_to_code

example : ∀ {T : Type} {code model bad : T → Prop}, (∀ t, model t → bad t → code t) → Transfer.Witness model bad → Transfer.Witness code bad := @Transfer.existential_to_code
#print axioms Transfer.existential_to_code

example : ∀ {T : Type} {code model good : T → Prop}, Transfer.Holds model good → Transfer.Witness code (fun t => ¬ good t) → ¬ (∀ t, code t → model t) := @Transfer.counterexample_disputes_coverage
#print axioms Transfer.counterexample_disputes_coverage

example : ∃ code model bad : Bool → Prop, (∀ t, code t → model t) ∧ (∃ t, code t ∧ model t) ∧ Transfer.Witness model bad ∧ ¬ Transfer.Witness code bad := @Transfer.coverage_insufficient_for_existence
#print axioms Transfer.coverage_insufficient_for_existence

example : ∃ code model good : Bool → Prop, (∃ t, code t ∧ model t ∧ good t) ∧ Transfer.Holds model good ∧ ¬ Transfer.Holds code good := @Transfer.replay_insufficient_for_universal
#print axioms Transfer.replay_insufficient_for_universal

example : ¬ ∃ f, QueueScope.Active f ∧ QueueGate.Restore f ∧ QueueGate.Keeps f := @QueueGate.joint_infeasible
#print axioms QueueGate.joint_infeasible

example : QueueGate.Keeps (QueueScope.lift false) := @QueueGate.conditionalKeeps
#print axioms QueueGate.conditionalKeeps

example : ¬ QueueGate.Restore (QueueScope.lift false) := @QueueGate.conditionalNotRestore
#print axioms QueueGate.conditionalNotRestore

example : QueueGate.Refusal (QueueScope.lift false) := @QueueGate.refusalKeeps
#print axioms QueueGate.refusalKeeps

example : ∀ (s : QueueScope.Memory) (a : Action), s.1.1.length ≤ 10 → ((QueueScope.immediateOnly (QueueScope.immediateOnly s a).1 .undo).2 = .ok ↔ a = .pop ∧ s.1.1 ≠ []) := @QueueScope.immediateExactly
#print axioms QueueScope.immediateExactly

theorem recordedSize : ([1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11] : List Nat).length = 11 := by decide
#print axioms recordedSize

theorem checkedBound : ∀ w : List Action, ∀ o ∈ run 10 false ([], none) w, o.1.length ≤ 10 := fun w => capacityRun 10 false ([], none) w (by decide)
#print axioms checkedBound

theorem checkedRetention : ∀ (s : State) (x : Nat), (step 10 false s (.push x)).1.2 = s.2 := fun s x => retained 10 false s x
#print axioms checkedRetention

theorem repairedReplay : (run 10 false ([], none) (((List.range 10).map fun i => Action.push (i+1)) ++ [.pop, .push 11, .undo])).map Prod.fst = [[1], [1, 2], [1, 2, 3], [1, 2, 3, 4], [1, 2, 3, 4, 5], [1, 2, 3, 4, 5, 6], [1, 2, 3, 4, 5, 6, 7], [1, 2, 3, 4, 5, 6, 7, 8], [1, 2, 3, 4, 5, 6, 7, 8, 9], [1, 2, 3, 4, 5, 6, 7, 8, 9, 10], [2, 3, 4, 5, 6, 7, 8, 9, 10], [2, 3, 4, 5, 6, 7, 8, 9, 10, 11], [2, 3, 4, 5, 6, 7, 8, 9, 10, 11]] := by decide
#print axioms repairedReplay

theorem checkedNoOverflow : ¬ ∃ w : List Action, ∃ o ∈ run 10 false ([], none) w, o.1.length > 10 := by intro h; obtain ⟨w,o,ho,hgt⟩ := h; exact Nat.not_lt_of_ge (checkedBound w o ho) hgt
#print axioms checkedNoOverflow

theorem checkedPush : ∀ (s : QueueScope.Memory) (y : Nat), s.1.1.length < 10 → ((QueueScope.lift false) s (.push y)).1.1.1 = s.1.1 ++ [y] ∧ ((QueueScope.lift false) s (.push y)).2 = .ok := QueueScope.keepActive.1.2.1
#print axioms checkedPush

theorem checkedPop : ∀ (x : Nat) (xs : List Nat) (h : Option Nat) (b : Bool), xs.length < 10 → let p := (QueueScope.lift false) ((x::xs,h),b) .pop; p.1.1 = (xs,some x) ∧ p.2 = .item x := QueueScope.keepActive.1.2.2.1
#print axioms checkedPop

theorem checkedImmediate : ∀ (x : Nat) (xs : List Nat) (h : Option Nat) (b : Bool), xs.length < 10 → let u := (QueueScope.lift false) ((QueueScope.lift false) ((x::xs,h),b) .pop).1 .undo; u.1.1.1 = x::xs ∧ u.2 = .ok := QueueScope.keepActive.1.2.2.2.1
#print axioms checkedImmediate

theorem checkedEnds : QueueScope.Ends (QueueScope.lift false) := QueueScope.keepActive.1.2.2.2.2
#print axioms checkedEnds

theorem checkedDelayed : QueueScope.Delayed (QueueScope.lift false) := QueueScope.keepDelayed
#print axioms checkedDelayed

theorem checkedNotRestore : ¬ QueueGate.Restore (QueueScope.lift false) := QueueGate.conditionalNotRestore
#print axioms checkedNotRestore

theorem checkedKeeps : QueueGate.Keeps (QueueScope.lift false) := QueueGate.conditionalKeeps
#print axioms checkedKeeps

theorem checkedRefusal : QueueGate.Refusal (QueueScope.lift false) := QueueGate.refusalKeeps
#print axioms checkedRefusal

theorem path_keep : QueueScope.examplePath (QueueScope.lift false) = [((([1], none), false), .ok), ((([1, 2], none), false), .ok), ((([2], some 1), false), .item 1), ((([2, 3], some 1), false), .ok), ((([1, 2, 3], none), false), .ok)] := rfl
#print axioms path_keep

theorem path_forget : QueueScope.examplePath (QueueScope.lift true) = [((([1], none), false), .ok), ((([1, 2], none), false), .ok), ((([2], some 1), false), .item 1), ((([2, 3], none), false), .ok), ((([2, 3], none), false), .fail)] := rfl
#print axioms path_forget

theorem path_immediateOnly : QueueScope.examplePath QueueScope.immediateOnly = [((([1], none), false), .ok), ((([1, 2], none), false), .ok), ((([2], some 1), true), .item 1), ((([2, 3], some 1), false), .ok), ((([2, 3], some 1), false), .fail)] := rfl
#print axioms path_immediateOnly

theorem gate_initial_as_requested : QueueGate.Named QueueScope.Baseline [⟨some true, some true, some true⟩, ⟨some true, some false, some true⟩] [.keep, .forget] ∧ QueueGate.initial = [⟨some true, some true, some true⟩, ⟨some true, some false, some true⟩] ∧ Acceptance.review [⟨some true, some true, some true⟩, ⟨some true, some false, some true⟩] false true = .defer := ⟨QueueGate.initial_named, by decide⟩
#print axioms gate_initial_as_requested

theorem gate_initial_with_explicit_priority : QueueGate.Named QueueScope.Baseline [⟨some true, some true, some true⟩, ⟨some true, some false, some true⟩] [.keep, .forget] ∧ QueueGate.initial = [⟨some true, some true, some true⟩, ⟨some true, some false, some true⟩] ∧ Acceptance.review [⟨some true, some true, some true⟩, ⟨some true, some false, some true⟩] true true = .accept := ⟨QueueGate.initial_named, by decide⟩
#print axioms gate_initial_with_explicit_priority

theorem gate_initial_without_further_test : QueueGate.Named QueueScope.Baseline [⟨some true, some true, some true⟩, ⟨some true, some false, some true⟩] [.keep, .forget] ∧ QueueGate.initial = [⟨some true, some true, some true⟩, ⟨some true, some false, some true⟩] ∧ Acceptance.review [⟨some true, some true, some true⟩, ⟨some true, some false, some true⟩] true false = .defer := ⟨QueueGate.initial_named, by decide⟩
#print axioms gate_initial_without_further_test

theorem gate_retainedPair_as_requested : QueueGate.Named QueueScope.Active [⟨some true, some true, some true⟩, ⟨some false, some false, some true⟩] [.keep, .forget] ∧ QueueGate.retainedPair = [⟨some true, some true, some true⟩, ⟨some false, some false, some true⟩] ∧ Acceptance.review [⟨some true, some true, some true⟩, ⟨some false, some false, some true⟩] false false = .defer := ⟨QueueGate.retainedPair_named, by decide⟩
#print axioms gate_retainedPair_as_requested

theorem gate_retainedPair_with_explicit_priority : QueueGate.Named QueueScope.Active [⟨some true, some true, some true⟩, ⟨some false, some false, some true⟩] [.keep, .forget] ∧ QueueGate.retainedPair = [⟨some true, some true, some true⟩, ⟨some false, some false, some true⟩] ∧ Acceptance.review [⟨some true, some true, some true⟩, ⟨some false, some false, some true⟩] false false = .defer := ⟨QueueGate.retainedPair_named, by decide⟩
#print axioms gate_retainedPair_with_explicit_priority

theorem gate_retainedPair_without_further_test : QueueGate.Named QueueScope.Active [⟨some true, some true, some true⟩, ⟨some false, some false, some true⟩] [.keep, .forget] ∧ QueueGate.retainedPair = [⟨some true, some true, some true⟩, ⟨some false, some false, some true⟩] ∧ Acceptance.review [⟨some true, some true, some true⟩, ⟨some false, some false, some true⟩] false false = .defer := ⟨QueueGate.retainedPair_named, by decide⟩
#print axioms gate_retainedPair_without_further_test

theorem gate_extended_as_requested : QueueGate.Named QueueScope.Active [⟨some true, some true, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some false, some true⟩] [.keep, .forget, .immediate] ∧ QueueGate.extended = [⟨some true, some true, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some false, some true⟩] ∧ Acceptance.review [⟨some true, some true, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some false, some true⟩] false true = .defer := ⟨QueueGate.extended_named, by decide⟩
#print axioms gate_extended_as_requested

theorem gate_extended_with_explicit_priority : QueueGate.Named QueueScope.Active [⟨some true, some true, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some false, some true⟩] [.keep, .forget, .immediate] ∧ QueueGate.extended = [⟨some true, some true, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some false, some true⟩] ∧ Acceptance.review [⟨some true, some true, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some false, some true⟩] true true = .accept := ⟨QueueGate.extended_named, by decide⟩
#print axioms gate_extended_with_explicit_priority

theorem gate_extended_without_further_test : QueueGate.Named QueueScope.Active [⟨some true, some true, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some false, some true⟩] [.keep, .forget, .immediate] ∧ QueueGate.extended = [⟨some true, some true, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some false, some true⟩] ∧ Acceptance.review [⟨some true, some true, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some false, some true⟩] true false = .defer := ⟨QueueGate.extended_named, by decide⟩
#print axioms gate_extended_without_further_test
