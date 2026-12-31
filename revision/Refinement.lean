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

#print axioms refines_trans
#print axioms retained_after_retraction
#print axioms protected_after_retraction
#print axioms retraction_can_lose_guarantees
#print axioms joint_preserves_observations
#print axioms observable_loss_refutes_faithfulness
#print axioms joint_implies_pointwise
#print axioms expansion_witnesses
#print axioms no_vacuous_guarantee
#print axioms no_unrealized_revision
#print axioms no_empty_old_domain
#print axioms no_gain_on_unchanged_domain
#print axioms erased_projection_rejected
#print axioms capacity_expansion
#print axioms fixed_ten_faithful
#print axioms symmetric_iff_uniform
#print axioms exception_breaks_symmetry
#print axioms uniform_policies_distinguishable
#print axioms symmetry_and_restoration
#print axioms same_pointwise_observations
#print axioms pointwise_not_joint
#print axioms illustrative_repair_order

end Refinement
