/- Hoisting an endpoint requirement to an earlier prefix changes what the
   accepted monitor must guarantee. It does not prove that the simulator
   found the right prefix. -/
namespace AuditContract

def alertedBy (m : Mode) (bits : List Bool) : Prop :=
  ∃ earlier later, bits = earlier ++ later ∧ earlier ≠ [] ∧ (run m earlier).alert = true

theorem alertedBy_iff {m : Mode} (ok : verified m = true) (bits : List Bool) :
    alertedBy m bits ↔ (run m bits).alert = true := by
  constructor
  · rintro ⟨xs,ys,rfl,_,a⟩
    exact retained ok xs ys a
  · intro a
    refine ⟨bits,[],(List.append_nil bits).symm,?_,a⟩
    intro e
    subst bits
    cases a

-- A visible history and all of its extensions are mapped to hits step by step.
-- Nothing in the rule sees the future length or the hidden deadline.
theorem timely_release {m : Mode} {kept added : List Requirement} {rows : List Acceptance.Row}
    {license useful : Bool} (h : release m kept added rows license useful = true)
    {α : Type} (hit : α → Bool) (xs : List α) (expected : Bool)
    (protectedWord : (xs.map hit, expected) ∈ kept ++ added) :
    (alertedBy m (xs.map hit) ↔ expected = true) ∧
    (expected = true → ∀ more, (run m ((xs ++ more).map hit)).alert = true) := by
  have v : verified m = true := by
    simp only [release, eligible, Bool.and_eq_true] at h
    exact h.1.1.1
  obtain ⟨_,_,_,out⟩ := release_sound h
  have atDeadline : (run m (xs.map hit)).alert = expected := (out _ protectedWord).1
  constructor
  · rw [alertedBy_iff v, atDeadline]
  · intro yes more
    rw [List.map_append]
    exact retained v _ _ (atDeadline.trans yes)

theorem finalAnswerInsufficient :
    verified .ever = true ∧ (run .ever [false,true]).alert = true ∧
    ¬ alertedBy .ever [false] := by
  refine ⟨persistentChecked.1,by decide,?_⟩
  rw [alertedBy_iff persistentChecked.1]
  decide

end AuditContract
#print axioms AuditContract.alertedBy_iff
#print axioms AuditContract.timely_release
#print axioms AuditContract.finalAnswerInsufficient
