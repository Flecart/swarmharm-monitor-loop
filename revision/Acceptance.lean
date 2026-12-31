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
#print axioms Acceptance.accept_iff
#print axioms Acceptance.reject_iff
#print axioms Acceptance.accept_sound
#print axioms Acceptance.reject_sound
#print axioms Acceptance.defer_empty
#print axioms Acceptance.no_preference_no_accept
#print axioms Acceptance.consequence_not_restriction
#print axioms Acceptance.accept_persists
#print axioms Acceptance.reject_persists
#print axioms Acceptance.impossible_not_accepted
