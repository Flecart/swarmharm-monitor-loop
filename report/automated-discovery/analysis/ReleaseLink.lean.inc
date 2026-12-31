/- Compose the earlier release theorem with the logical bounds.
   The two representation hypotheses are supplied by the translator. -/
namespace AuditContract
theorem releasedAdmissible {m : Mode} {kept added : List Requirement} {rows : List Acceptance.Row}
    {license useful : Bool} (h : release m kept added rows license useful = true)
    {α : Type} (hit : α → Bool) (P N : Obligation.Rule α)
    (pos : ∀ u, P u → (u.map hit, true) ∈ kept ++ added)
    (neg : ∀ u, N u → (u.map hit, false) ∈ kept ++ added) :
    Obligation.Admissible P N (fun u => (run m (u.map hit)).alert = true) := by
  obtain ⟨_,_,_,_,_,_,persist,_⟩ := eligible_sound h
  obtain ⟨_,_,_,answered⟩ := release_sound h
  constructor
  · intro h0
    cases h0
  · rintro u v ⟨suffix, rfl⟩ raised
    rw [List.map_append]
    exact persist _ _ raised
  · exact fun {u} hp => (answered _ (pos u hp)).1
  · intro u hn raised
    have contra : (run m (u.map hit)).alert = false := (answered _ (neg u hn)).1
    cases contra.symm.trans raised
end AuditContract
#print axioms AuditContract.releasedAdmissible
