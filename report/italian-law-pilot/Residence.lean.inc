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
