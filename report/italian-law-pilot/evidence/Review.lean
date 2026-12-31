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

/- Italian IMU pilot, 2026-12-31 v1.
   Append to the repository's revision/Acceptance.lean. All legal readings,
   the scope and the comparison criterion are given premises. -/
namespace Residence
set_option autoImplicit false

/-- Two genuine principal homes, with ordinary separate owners. -/
inductive Location where
  | same | different
  deriving DecidableEq, Repr

/-- The fixed comparison has two possible homes, so the count is 0, 1 or 2.
    The two last fields concern a single candidate dwelling each. -/
structure Rule where
  same : Fin 3
  different : Fin 3
  registeredOnly : Bool
  occupiedOnly : Bool
  deriving DecidableEq, Repr

/-- Keep the two individual criteria fixed in the two negative controls. -/
def controls (m : Rule) : Bool := !m.registeredOnly && !m.occupiedOnly

/-- This records only the old upper bound for the same municipality. -/
def limit (m : Rule) : Bool := m.same < 2

/-- The two people both qualify when they are separate households by stipulation. -/
def count (m : Rule) (place : Location) (married : Bool) : Fin 3 :=
  if !married then 2 else match place with
    | .same => m.same
    | .different => m.different

/-- This is a proposed test under specified circumstances, not a universal legal principle. -/
def neutral (m : Rule) : Bool := m.same == 2 && m.different == 2

def ministry : Rule := ⟨1, 2, false, false⟩
def restrictive : Rule := ⟨1, 0, false, false⟩
def individual : Rule := ⟨2, 2, false, false⟩

/-- In the restricted grammar a special rule takes priority when applicable.
    The two-home exception is invented for comparison. -/
inductive Special where
  | none | local_one | either_one | either_two
  deriving DecidableEq

structure Clauses where
  family : Bool
  special : Special
  deriving DecidableEq

def forSpouses (c : Clauses) (place : Location) : Fin 3 :=
  let base : Fin 3 := if c.family then 0 else 2
  match c.special with
  | .none => base
  | .local_one => if place = .same then 1 else base
  | .either_one => 1
  | .either_two => 2

def project (c : Clauses) : Rule :=
  ⟨forSpouses c .same, forSpouses c .different, false, false⟩

def disposition : Clauses := ⟨false, .none⟩
def alternate : Clauses := ⟨true, .either_two⟩

/-- Expanding the single-home concession to both locations still loses one home. -/
theorem narrow_edit :
    project ⟨true, .local_one⟩ = restrictive ∧
    project ⟨true, .either_one⟩ = ⟨1, 1, false, false⟩ ∧
    neutral (project ⟨true, .either_one⟩) = false := by decide

/-- When a special rule can at most grant one home, only one edit passes in this grammar. -/
theorem edit_boundary (c : Clauses) (h : c.special ≠ .either_two) :
    neutral (project c) = true ↔ c = disposition := by
  rcases c with ⟨b, s⟩
  cases b <;> cases s <;> first | decide | exact absurd rfl h

/-- An expanded grammar admits different clause structures with exactly the same table. -/
theorem indistinguishable :
    project alternate = project disposition ∧ project disposition = individual ∧
    alternate ≠ disposition := by decide

/-- Every deterministic scorer that sees only these outputs must tie the two edits. -/
theorem scores_tie {α : Type} (score : Rule → α) :
    score (project alternate) = score (project disposition) :=
  congrArg score indistinguishable.1

/-- Unit cost per changed field relative to the restrictive starting point.
    This models a hypothetical search heuristic, never legal priority. -/
def changes (c : Clauses) : Nat :=
  (if c.family then 0 else 1) + (if c.special = .local_one then 0 else 1)

/-- The unique passing edit costing at most one is the synthetic exception. -/
theorem cheapest_edit (c : Clauses) :
    (neutral (project c) = true ∧ changes c ≤ 1) ↔ c = alternate := by
  rcases c with ⟨b, s⟩
  cases b <;> cases s <;> decide

/-- The two clause changes in the encoded disposition cost more under that heuristic. -/
theorem cost_gap :
    changes alternate = 1 ∧ changes disposition = 2 := by decide

/-- No two rules agreeing on the tested input can expose a shared failure
    there by comparison alone. The value to compare against is a premise. -/
theorem shared_gap {M X Y : Type} (out : M → X → Y) (models : M → Prop)
    (x : X) (v expected : Y) (all : ∀ m, models m → out m x = v)
    (diff : v ≠ expected) :
    (∀ m n, models m → models n → out m x = out n x) ∧
    (∀ m, models m → out m x ≠ expected) := by
  constructor
  · intro m n hm hn
    exact (all m hm).trans (all n hn).symm
  · intro m hm
    rw [all m hm]
    exact diff

/-- Exactly one of the four paired snapshots separates the historical readings. -/
theorem split (place : Location) (married : Bool) :
    count ministry place married ≠ count restrictive place married ↔
      place = .different ∧ married = true := by
  cases place <;> cases married <;> decide

/-- In the same municipality both give one instead of two after marriage. -/
theorem common_limit :
    ∀ m : Rule, (m = ministry ∨ m = restrictive) →
    count m .same false = 2 ∧ count m .same true = 1 := by
  intro m hm
  rcases hm with rfl | rfl <;> decide

/-- An outcome-only repair can fit the other-municipality case and still fail locally. -/
theorem incomplete_repair :
    count ministry .different true = count individual .different true ∧
    count ministry .same true ≠ count individual .same true ∧
    controls ministry = true ∧ controls individual = true := by decide

/-- No edit that preserves the old local ceiling can satisfy the proposed test. -/
theorem old_incompatible (m : Rule) (h : limit m = true) : neutral m = false := by
  have sm : m.same < 2 := by simpa [limit] using h
  have different : m.same ≠ 2 := by omega
  simp [neutral, different]

/-- On this interface only, the proposed test and both controls determine the table. -/
theorem unique_table (m : Rule) :
    controls m = true ∧ neutral m = true ↔ m = individual := by
  rcases m with ⟨s, d, reg, occ⟩
  simp [controls, neutral, individual]
  grind

/-- Enumerate every response table exactly in the Python order. -/
def rules : List Rule :=
  ([0, 1, 2] : List (Fin 3)).flatMap fun s =>
  ([0, 1, 2] : List (Fin 3)).flatMap fun d =>
  [false, true].flatMap fun r =>
  [false, true].map fun o => ⟨s,d,r,o⟩

theorem distinct_tables : rules.length = 36 ∧ rules.Nodup := by decide

theorem complete (m : Rule) : m ∈ rules := by
  rcases m with ⟨s, d, r, o⟩
  have vals : ∀ i : Fin 3, i = 0 ∨ i = 1 ∨ i = 2 := by decide
  rcases vals s with rfl | rfl | rfl <;>
    rcases vals d with rfl | rfl | rfl <;> cases r <;> cases o <;> decide

/-- All four comparison inputs exist for every table. The trigger is unconditional. -/
def baseline (keep : Bool) (m : Rule) : Bool :=
  controls m && (!keep || limit m)

def row (keep : Bool) (m : Rule) : Acceptance.Row :=
  ⟨some (baseline keep m), some (neutral m), some true⟩

def rows (keep : Bool) : List Acceptance.Row := rules.map (row keep)

/-- The gate's table covers this type. No claim concerns all defensible legal readings. -/
theorem coverage (keep : Bool) :
    Acceptance.Covered (fun m => baseline keep m = true)
      (fun m => neutral m = true) (fun _ => True) (rows keep) := by
  have valid (m : Rule) :
      Acceptance.Represents (fun n => baseline keep n = true)
        (fun n => neutral n = true) (fun _ => True) (row keep m) m := by
    simp [Acceptance.Represents, Acceptance.Agrees, row]
  constructor
  · intro r hr
    obtain ⟨m, _, rfl⟩ := List.mem_map.mp hr
    exact ⟨m, valid m⟩
  · intro m
    exact ⟨_, List.mem_map.mpr ⟨m, complete m, rfl⟩, valid m⟩

/-- The old cap blocks a strict addition regardless of the two supplied policy flags. -/
theorem cannot_append (licensed useful : Bool) :
    Acceptance.review (rows true) licensed useful = .defer := by
  cases licensed <;> cases useful <;> decide

/-- Recomputing on the retained obligations leaves two necessary policy premises. -/
theorem conditional_gate (licensed useful : Bool) :
    Acceptance.review (rows false) licensed useful =
      if licensed && useful then .accept else .defer := by
  cases licensed <;> cases useful <;> decide

/-- The authority map is a deliberately supplied whitelist for the historical replay. -/
inductive Issue where | imu | ici | inventory deriving DecidableEq
inductive Source where | order94 | judgment209 | judgment49 | judgment112 deriving DecidableEq
inductive Effect where | question | revise | uphold | unrelated deriving DecidableEq

def dispositionFor : Issue → Source → Effect
  | .imu, .order94 => .question
  | .imu, .judgment209 | .ici, .judgment112 => .revise
  | .inventory, .judgment49 => .uphold
  | _, _ => .unrelated

/-- A referral and an analogy cannot license this replacement under the given policy. -/
theorem scope_checks :
    dispositionFor .imu .order94 = .question ∧ dispositionFor .imu .judgment209 = .revise ∧
    dispositionFor .imu .judgment112 = .unrelated ∧ dispositionFor .ici .order94 = .unrelated ∧
    dispositionFor .ici .judgment209 = .unrelated ∧ dispositionFor .ici .judgment112 = .revise := by decide

inductive TaxYear where | y2012 | y2014 deriving DecidableEq

/-- On the two supplied years, a builder owns a qualifying unlet building held for sale. -/
def fullyExempt : TaxYear → Bool
  | .y2012 => false
  | .y2014 => true

/-- A change in outcomes can coexist with a rejection of a constitutional challenge. -/
theorem time_control :
    fullyExempt .y2012 ≠ fullyExempt .y2014 ∧
    dispositionFor .inventory .judgment49 = .uphold ∧
    dispositionFor .imu .judgment49 = .unrelated := by decide

def authorized (s : Source) (c : Clauses) : Bool :=
  decide (dispositionFor .imu s = .revise) && decide (c = disposition)

/-- Under the supplied source policy, identical answers cannot justify an unrelated edit. -/
theorem authorize_edit (s : Source) (c : Clauses) (replay : Bool) :
    Acceptance.review (rows false) (authorized s c) replay = .accept ↔
      s = .judgment209 ∧ c = disposition ∧ replay = true := by
  rw [conditional_gate]
  cases s <;> cases replay <;> simp [authorized, dispositionFor]

/-- Proven occupancy is an input. An unknown fact is not a negative finding. -/
def imu (registered lives : Bool) : Bool := registered && lives

theorem missing_fact :
    imu true false ≠ imu true true ∧ imu false false = imu false true := by decide

/-- A deliberately narrow test of transfer, after habitual occupation has been established.
    The ICI presumption and any evidentiary burden are outside this model. -/
def iciEstablished (lives : Bool) : Bool := lives

theorem transfer_boundary :
    imu false true ≠ iciEstablished true ∧ imu true true = iciEstablished true := by decide

end Residence

#print axioms Residence.narrow_edit
#print axioms Residence.edit_boundary
#print axioms Residence.indistinguishable
#print axioms Residence.scores_tie
#print axioms Residence.cheapest_edit
#print axioms Residence.cost_gap
#print axioms Residence.shared_gap
#print axioms Residence.split
#print axioms Residence.common_limit
#print axioms Residence.incomplete_repair
#print axioms Residence.old_incompatible
#print axioms Residence.unique_table
#print axioms Residence.distinct_tables
#print axioms Residence.complete
#print axioms Residence.coverage
#print axioms Residence.cannot_append
#print axioms Residence.conditional_gate
#print axioms Residence.scope_checks
#print axioms Residence.time_control
#print axioms Residence.authorize_edit
#print axioms Residence.missing_fact
#print axioms Residence.transfer_boundary
theorem audit_inputs :
  Residence.project ⟨false, .none⟩ = ⟨2, 2, false, false⟩ ∧
  Residence.changes ⟨false, .none⟩ = 2 ∧
  Residence.neutral (Residence.project ⟨false, .none⟩) = true ∧
  decide ((⟨false, .none⟩ : Residence.Clauses) = Residence.disposition) = true ∧
  Residence.project ⟨false, .local_one⟩ = ⟨1, 2, false, false⟩ ∧
  Residence.changes ⟨false, .local_one⟩ = 1 ∧
  Residence.neutral (Residence.project ⟨false, .local_one⟩) = false ∧
  decide ((⟨false, .local_one⟩ : Residence.Clauses) = Residence.disposition) = false ∧
  Residence.project ⟨false, .either_one⟩ = ⟨1, 1, false, false⟩ ∧
  Residence.changes ⟨false, .either_one⟩ = 2 ∧
  Residence.neutral (Residence.project ⟨false, .either_one⟩) = false ∧
  decide ((⟨false, .either_one⟩ : Residence.Clauses) = Residence.disposition) = false ∧
  Residence.project ⟨false, .either_two⟩ = ⟨2, 2, false, false⟩ ∧
  Residence.changes ⟨false, .either_two⟩ = 2 ∧
  Residence.neutral (Residence.project ⟨false, .either_two⟩) = true ∧
  decide ((⟨false, .either_two⟩ : Residence.Clauses) = Residence.disposition) = false ∧
  Residence.project ⟨true, .none⟩ = ⟨0, 0, false, false⟩ ∧
  Residence.changes ⟨true, .none⟩ = 1 ∧
  Residence.neutral (Residence.project ⟨true, .none⟩) = false ∧
  decide ((⟨true, .none⟩ : Residence.Clauses) = Residence.disposition) = false ∧
  Residence.project ⟨true, .local_one⟩ = ⟨1, 0, false, false⟩ ∧
  Residence.changes ⟨true, .local_one⟩ = 0 ∧
  Residence.neutral (Residence.project ⟨true, .local_one⟩) = false ∧
  decide ((⟨true, .local_one⟩ : Residence.Clauses) = Residence.disposition) = false ∧
  Residence.project ⟨true, .either_one⟩ = ⟨1, 1, false, false⟩ ∧
  Residence.changes ⟨true, .either_one⟩ = 1 ∧
  Residence.neutral (Residence.project ⟨true, .either_one⟩) = false ∧
  decide ((⟨true, .either_one⟩ : Residence.Clauses) = Residence.disposition) = false ∧
  Residence.project ⟨true, .either_two⟩ = ⟨2, 2, false, false⟩ ∧
  Residence.changes ⟨true, .either_two⟩ = 1 ∧
  Residence.neutral (Residence.project ⟨true, .either_two⟩) = true ∧
  decide ((⟨true, .either_two⟩ : Residence.Clauses) = Residence.disposition) = false ∧
  Residence.dispositionFor .imu .order94 = .question ∧
  Residence.dispositionFor .imu .judgment209 = .revise ∧
  Residence.dispositionFor .imu .judgment49 = .unrelated ∧
  Residence.dispositionFor .imu .judgment112 = .unrelated ∧
  Residence.dispositionFor .ici .order94 = .unrelated ∧
  Residence.dispositionFor .ici .judgment209 = .unrelated ∧
  Residence.dispositionFor .ici .judgment49 = .unrelated ∧
  Residence.dispositionFor .ici .judgment112 = .revise ∧
  Residence.dispositionFor .inventory .order94 = .unrelated ∧
  Residence.dispositionFor .inventory .judgment209 = .unrelated ∧
  Residence.dispositionFor .inventory .judgment49 = .uphold ∧
  Residence.dispositionFor .inventory .judgment112 = .unrelated ∧
  Residence.fullyExempt .y2012 = false ∧
  Residence.fullyExempt .y2014 = true := by decide
#print axioms audit_inputs
theorem audit_append_to_old : Residence.rows true = [⟨some true, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some true, some true⟩, ⟨some false, some true, some true⟩, ⟨some false, some true, some true⟩, ⟨some false, some true, some true⟩] ∧ (Residence.authorized .judgment209 ⟨false, .none⟩ = true ∧ (Acceptance.review [⟨some true, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some true, some true⟩, ⟨some false, some true, some true⟩, ⟨some false, some true, some true⟩, ⟨some false, some true, some true⟩] true false = .defer)) := ⟨by decide, by decide⟩
#print axioms audit_append_to_old
theorem audit_generic_gate_if_given_a_principle : Residence.rows false = [⟨some true, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some true, some true⟩, ⟨some false, some true, some true⟩, ⟨some false, some true, some true⟩, ⟨some false, some true, some true⟩] ∧ (Acceptance.review [⟨some true, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some true, some true⟩, ⟨some false, some true, some true⟩, ⟨some false, some true, some true⟩, ⟨some false, some true, some true⟩] true true = .accept) := ⟨by decide, by decide⟩
#print axioms audit_generic_gate_if_given_a_principle
theorem audit_order_only : Residence.rows false = [⟨some true, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some true, some true⟩, ⟨some false, some true, some true⟩, ⟨some false, some true, some true⟩, ⟨some false, some true, some true⟩] ∧ (Residence.authorized .order94 ⟨false, .none⟩ = false ∧ (Acceptance.review [⟨some true, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some true, some true⟩, ⟨some false, some true, some true⟩, ⟨some false, some true, some true⟩, ⟨some false, some true, some true⟩] false true = .defer)) := ⟨by decide, by decide⟩
#print axioms audit_order_only
theorem audit_same_tax_wrong_clause : Residence.rows false = [⟨some true, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some true, some true⟩, ⟨some false, some true, some true⟩, ⟨some false, some true, some true⟩, ⟨some false, some true, some true⟩] ∧ (Residence.authorized .judgment49 ⟨false, .none⟩ = false ∧ (Acceptance.review [⟨some true, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some true, some true⟩, ⟨some false, some true, some true⟩, ⟨some false, some true, some true⟩, ⟨some false, some true, some true⟩] false true = .defer)) := ⟨by decide, by decide⟩
#print axioms audit_same_tax_wrong_clause
theorem audit_wrong_tax : Residence.rows false = [⟨some true, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some true, some true⟩, ⟨some false, some true, some true⟩, ⟨some false, some true, some true⟩, ⟨some false, some true, some true⟩] ∧ (Residence.authorized .judgment112 ⟨false, .none⟩ = false ∧ (Acceptance.review [⟨some true, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some true, some true⟩, ⟨some false, some true, some true⟩, ⟨some false, some true, some true⟩, ⟨some false, some true, some true⟩] false true = .defer)) := ⟨by decide, by decide⟩
#print axioms audit_wrong_tax
theorem audit_same_outcomes_wrong_edit : Residence.rows false = [⟨some true, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some true, some true⟩, ⟨some false, some true, some true⟩, ⟨some false, some true, some true⟩, ⟨some false, some true, some true⟩] ∧ (Residence.authorized .judgment209 ⟨true, .either_two⟩ = false ∧ (Acceptance.review [⟨some true, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some true, some true⟩, ⟨some false, some true, some true⟩, ⟨some false, some true, some true⟩, ⟨some false, some true, some true⟩] false true = .defer)) := ⟨by decide, by decide⟩
#print axioms audit_same_outcomes_wrong_edit
theorem audit_missing_replay : Residence.rows false = [⟨some true, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some true, some true⟩, ⟨some false, some true, some true⟩, ⟨some false, some true, some true⟩, ⟨some false, some true, some true⟩] ∧ (Residence.authorized .judgment209 ⟨false, .none⟩ = true ∧ (Acceptance.review [⟨some true, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some true, some true⟩, ⟨some false, some true, some true⟩, ⟨some false, some true, some true⟩, ⟨some false, some true, some true⟩] true false = .defer)) := ⟨by decide, by decide⟩
#print axioms audit_missing_replay
theorem audit_after_ruling : Residence.rows false = [⟨some true, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some true, some true⟩, ⟨some false, some true, some true⟩, ⟨some false, some true, some true⟩, ⟨some false, some true, some true⟩] ∧ (Residence.authorized .judgment209 ⟨false, .none⟩ = true ∧ (Acceptance.review [⟨some true, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some false, some false, some true⟩, ⟨some true, some true, some true⟩, ⟨some false, some true, some true⟩, ⟨some false, some true, some true⟩, ⟨some false, some true, some true⟩] true true = .accept)) := ⟨by decide, by decide⟩
#print axioms audit_after_ruling
