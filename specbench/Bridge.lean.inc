/- Appended to Contract.lean and the repository's revision/Acceptance.lean.
   No proposed model text is interpolated. The runner consumes the emitted
   machine verdicts and validates their transitions independently. -/
namespace AuditContract

def eligible (m : Mode) (rs : List Acceptance.Row) (candidate : Acceptance.Row)
    (licensed useful : Bool) : Bool :=
  verified m && decide (candidate ∈ rs) && Acceptance.yes candidate &&
  decide (Acceptance.review rs licensed useful = .accept)

theorem eligible_sound {m : Mode} {rs : List Acceptance.Row} {candidate : Acceptance.Row}
    {licensed useful : Bool} (h : eligible m rs candidate licensed useful = true) :
    (candidate ∈ rs ∧ Acceptance.yes candidate = true) ∧
    (∃ r ∈ rs, Acceptance.no r = true) ∧
    (∀ r ∈ rs, Acceptance.preserves r = true) ∧ licensed = true ∧ useful = true ∧
    (∀ ρ : Dovetail.Trace State, Dovetail.Temporal.Execution (· = initial) (machine m).Step ρ →
        Dovetail.Temporal.Always (fun s => safe s = true) ρ) ∧
    (∀ xs ys : List Bool, (run m xs).alert = true → (run m (xs ++ ys)).alert = true) ∧
    (∀ xs : List Bool, (run m (xs ++ [true,true])).alert = true) := by
  simp only [eligible, Bool.and_eq_true, decide_eq_true_eq] at h
  obtain ⟨⟨⟨v,mem⟩,good⟩,a⟩ := h
  obtain ⟨_,bad,kept,lic,prod⟩ := (Acceptance.accept_iff ..).mp a
  exact ⟨⟨mem,good⟩,bad,kept,lic,prod,fun _ e => safeExecution v e,retained v,byPair v⟩

theorem forgettingCannotPass (rs : List Acceptance.Row) (c : Acceptance.Row)
    (licensed useful : Bool) :
    eligible .last rs c licensed useful = false ∧ eligible .recent rs c licensed useful = false := by
  simp [eligible, forgettingFails.1, forgettingFails.2]

def stateString (s : State) : String :=
  String.ofList ([s.previous,s.seen,s.alert,s.owed].map fun b => if b then '1' else '0')

def states : List State := do
  let a ← [false,true]
  let b ← [false,true]
  let c ← [false,true]
  let d ← [false,true]
  pure ⟨a,b,c,d⟩

def exportTable : IO Unit := do
  for (name,m) in names do
    let edges := states.flatMap fun s => [stateString (advance m s false),stateString (advance m s true)]
    IO.println ("MODE " ++ name ++ " " ++ toString (verified m) ++ " " ++ String.intercalate "," edges)
end AuditContract

#print axioms AuditContract.eligible_sound
#print axioms AuditContract.forgettingCannotPass
#eval AuditContract.exportTable
