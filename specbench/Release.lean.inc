/- The inputs are monitor match words, not raw environment traces.
   Each word has a terminal review bit that an adopted specification protects. -/
namespace AuditContract

abbrev Requirement := List Bool × Bool

def meets (m : Mode) (rs : List Requirement) : Bool :=
  rs.all fun r => (run m r.1).alert == r.2

def nominee (m : Mode) (kept added : List Requirement) : Acceptance.Row :=
  ⟨some (verified m && meets m kept), some (meets m added), some (!added.isEmpty)⟩

def release (m : Mode) (kept added : List Requirement) (rows : List Acceptance.Row)
    (license useful : Bool) : Bool :=
  eligible m rows (nominee m kept added) license useful

theorem release_sound {m : Mode} {kept added : List Requirement} {rows : List Acceptance.Row}
    {license useful : Bool} (h : release m kept added rows license useful = true) :
    (∃ r ∈ rows, Acceptance.no r = true) ∧ license = true ∧ useful = true ∧
    ∀ r ∈ kept ++ added, (run m r.1).alert = r.2 ∧
      (r.2 = true → ∀ more, (run m (r.1 ++ more)).alert = true) := by
  obtain ⟨⟨_,good⟩,neg,_,lic,prod,_,persist,_⟩ := eligible_sound h
  simp only [Acceptance.yes, nominee, Bool.and_eq_true, beq_iff_eq,
    Option.some.injEq] at good
  obtain ⟨⟨_,old⟩,new⟩ := good
  refine ⟨neg,lic,prod,?_⟩
  intro r hr
  have terminal : (run m r.1).alert = r.2 := by
    rcases List.mem_append.mp hr with inOld | inNew
    · exact beq_iff_eq.mp (List.all_eq_true.mp old r inOld)
    · exact beq_iff_eq.mp (List.all_eq_true.mp new r inNew)
  exact ⟨terminal,fun raised more => persist _ more (terminal.trans raised)⟩

-- The equality to the named row matters. An unnamed compliant rival alone
-- must not be used to deploy the proposed program.
def receipt (m : Mode) (kept added : List Requirement) (rows : List Acceptance.Row)
    (proposed : Acceptance.Row) (license useful result : Bool) : Bool :=
  decide (nominee m kept added = proposed) && (release m kept added rows license useful == result)

theorem receipt_accept {m : Mode} {kept added : List Requirement} {rows : List Acceptance.Row}
    {proposed : Acceptance.Row} {license useful : Bool}
    (h : receipt m kept added rows proposed license useful true = true) :
    release m kept added rows license useful = true :=
  beq_iff_eq.mp (Bool.and_eq_true_iff.mp h).2

end AuditContract
#print axioms AuditContract.release_sound
#print axioms AuditContract.receipt_accept
