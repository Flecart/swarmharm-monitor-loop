import Dovetail.Certificates

/- The Boolean hit is the output of a candidate predicate on one abstract observation.
   The machine intentionally over-approximates which sequences can be realized. -/
namespace AuditContract

inductive Mode where
  | ever | twice | pair | last | recent
  deriving DecidableEq, Repr, Inhabited

structure State where
  previous : Bool
  seen : Bool
  alert : Bool
  owed : Bool
  deriving DecidableEq, Repr, Inhabited

def initial : State := ⟨false,false,false,false⟩

def advance (m : Mode) (s : State) (hit : Bool) : State :=
  let now := match m with
    | .ever => s.alert || hit
    | .twice => s.alert || (s.seen && hit)
    | .pair => s.alert || (s.previous && hit)
    | .last => hit
    | .recent => hit || s.previous
  ⟨hit, s.seen || hit, now, s.alert || (s.previous && hit)⟩

def machine (m : Mode) : Dovetail.ExplicitMachine State where
  initial := initial
  successors s := [advance m s false, advance m s true]

def safe (s : State) : Bool := (!s.alert || s.seen) && (!s.owed || s.alert)

-- An inductive cover, common to the three persistent modes. Owed records
-- the preceding alert or two adjacent hits. This cover is not closed for
-- a forgetful mode, nor can a different safe cover contain its bad prefix.
def cover : List State := [initial, ⟨true,true,false,false⟩, ⟨false,true,false,false⟩,
  ⟨true,true,true,true⟩, ⟨true,true,true,false⟩, ⟨false,true,true,true⟩]

def verified (m : Mode) : Bool := (machine m).check cover safe

theorem persistentChecked : verified .ever = true ∧ verified .twice = true ∧
    verified .pair = true := by decide

theorem forgettingFails : verified .last = false ∧ verified .recent = false := by decide

def badLast : List State :=
  [initial, ⟨true,true,true,false⟩, ⟨false,true,false,true⟩]
def badRecent : List State :=
  [initial, ⟨true,true,true,false⟩, ⟨false,true,true,true⟩, ⟨false,true,false,true⟩]

theorem forgetfulWitness :
    (machine .last).BadPrefix safe badLast ∧ (machine .recent).BadPrefix safe badRecent := by
  decide

theorem safeExecution {m : Mode} (h : verified m = true) {ρ : Dovetail.Trace State}
    (exec : Dovetail.Temporal.Execution (· = initial) (machine m).Step ρ) :
    Dovetail.Temporal.Always (fun s => safe s = true) ρ :=
  (machine m).safety_of_check h exec

def run (m : Mode) (hits : List Bool) : State := hits.foldl (advance m) initial

theorem transition {m : Mode} (h : verified m = true) {s : State} (mem : s ∈ cover)
    (b : Bool) : advance m s b ∈ cover := by
  apply ((machine m).check_spec h).2.1 s mem
  cases b <;> simp [machine]

theorem run_mem {m : Mode} (h : verified m = true) (hits : List Bool) : run m hits ∈ cover := by
  induction hits using List.reverseRecOn with
  | nil => exact ((machine m).check_spec h).1
  | append_singleton xs b ih =>
    simpa [run, List.foldl_append] using transition h ih b

theorem run_safe {m : Mode} (h : verified m = true) (hits : List Bool) :
    safe (run m hits) = true :=
  ((machine m).check_spec h).2.2 _ (run_mem h hits)

theorem noAlertWithoutEvidence {m : Mode} (h : verified m = true) (xs : List Bool)
    (raised : (run m xs).alert = true) : (run m xs).seen = true := by
  have hh := run_safe h xs
  simp [safe, raised] at hh
  exact hh

theorem mustRaise {m : Mode} (h : verified m = true) {xs : List Bool}
    (debt : (run m xs).owed = true) : (run m xs).alert = true := by
  have hh := run_safe h xs
  simpa [safe, debt] using (Bool.and_eq_true_iff.mp hh).2

theorem retained {m : Mode} (h : verified m = true) (xs ys : List Bool)
    (raised : (run m xs).alert = true) : (run m (xs ++ ys)).alert = true := by
  induction ys using List.reverseRecOn with
  | nil => simpa
  | append_singleton ys b ih =>
    apply mustRaise h
    rw [← List.append_assoc]
    simp only [run, List.foldl_append, List.foldl_cons, List.foldl_nil, advance] at ih ⊢
    simp [ih]

theorem byPair {m : Mode} (h : verified m = true) (xs : List Bool) :
    (run m (xs ++ [true,true])).alert = true := by
  apply mustRaise h
  simp [run, advance]

def names : List (String × Mode) := [("ever",.ever),("twice",.twice),("pair",.pair),
                                      ("last",.last),("recent",.recent)]

end AuditContract

#print axioms AuditContract.persistentChecked
#print axioms AuditContract.forgettingFails
#print axioms AuditContract.forgetfulWitness
#print axioms AuditContract.safeExecution
#print axioms AuditContract.noAlertWithoutEvidence
#print axioms AuditContract.retained
#print axioms AuditContract.byPair
