/- Append to AppendixF.lean. These corollaries derive an additional
   consequence about what one can discover from complete public logs. -/
namespace AppendixF

/- A model from the witness table violates precisely the omitted law.
   If it satisfied that law too, it would contradict five_checked. -/
theorem witness_exact (n : Nat) (pos : 0 < n) (w j : Law) :
    obey n (witness n w) j ↔ j ≠ w := by
  constructor
  · intro satisfied equal
    subst j
    apply five_checked n pos (witness n w) (witness_base n w)
    intro k
    by_cases same : k = w
    · rw [same]
      exact satisfied
    · exact other_laws n pos w k same
  · exact other_laws n pos w j

/- The two definitions are different presentations of the same step
   functions, with agreement on the full internal state at every input. -/
theorem fill_witness (n : Nat) : policy n .onFill = witness n .retain := by
  funext s op
  rcases s with ⟨xs,z⟩
  cases op <;> cases xs <;> cases z <;> rfl

theorem retain_witness (n : Nat) : policy n .retain = witness n .restore := by
  funext s op
  rcases s with ⟨xs,z⟩
  cases op <;> cases xs <;> cases z <;> rfl

/- A log oracle returns the whole public trace for each finite call list.
   A predicate on this object has access to all histories at once. -/
abbrev Logs := List Call → List (List Nat × Bool)

def Identifiable (n : Nat) (w : Law) : Prop :=
  ∃ judge : Logs → Prop, ∀ m : Mode,
    judge (logQ (policy n m) startQ) ↔ obey n (policy n m) w

private theorem obstruction (n : Nat) (pos : 0 < n) (a b : Mode) (w : Law)
    (yes : obey n (policy n a) w) (no : ¬ obey n (policy n b) w) :
    ¬ Identifiable n w := by
  rintro ⟨judge,correct⟩
  have public_eq : logQ (policy n a) startQ = logQ (policy n b) startQ :=
    funext (sameLog_checked n pos a b)
  have accepts := (correct a).mpr yes
  rw [public_eq] at accepts
  exact no ((correct b).mp accepts)

theorem hidden_obligations (n : Nat) (pos : 0 < n) :
    ¬ Identifiable n .retain ∧ ¬ Identifiable n .restore := by
  constructor
  · apply obstruction n pos .retain .onFill
    · rw [retain_witness, witness_exact n pos]
      intro h
      cases h
    · rw [fill_witness, witness_exact n pos]
      exact fun h => h rfl
  · apply obstruction n pos .onFill .retain
    · rw [fill_witness, witness_exact n pos]
      intro h
      cases h
    · rw [retain_witness, witness_exact n pos]
      exact fun h => h rfl

end AppendixF

#print axioms AppendixF.witness_exact
#print axioms AppendixF.fill_witness
#print axioms AppendixF.retain_witness
#print axioms AppendixF.hidden_obligations
