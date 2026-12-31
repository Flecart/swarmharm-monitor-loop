import Init

namespace FictionalAppeal

structure Record where
  issue : Nat
  deadline : Nat
  filed : Nat

structure History where
  record : Record
  delivered : Nat

def Valid (h : History) : Prop :=
  h.record.issue ≤ h.record.deadline ∧
  h.record.issue ≤ h.delivered ∧ h.delivered ≤ h.record.filed

def Timely (r : Record) : Prop := r.filed ≤ r.deadline

namespace Authority

def acceptsWith (grace : Nat) (h : History) : Prop :=
  h.record.filed ≤ max h.record.deadline (h.delivered + grace)

def accepts (h : History) : Prop := acceptsWith 3 h

end Authority

theorem timely_preserved_with (grace : Nat) (h : History) (ht : Timely h.record) :
    Authority.acceptsWith grace h :=
  Nat.le_trans ht (Nat.le_max_left _ _)

theorem timely_preserved (h : History) (ht : Timely h.record) : Authority.accepts h :=
  timely_preserved_with 3 h ht

/-- Filings gained relative to the original deadline, for any grace period. -/
theorem gained_iff (grace : Nat) (h : History) :
    (Authority.acceptsWith grace h ∧ ¬ Timely h.record) ↔
      h.record.deadline < h.record.filed ∧ h.record.filed ≤ h.delivered + grace := by
  unfold Authority.acceptsWith Timely
  omega

def delivered3 : History := ⟨⟨2, 8, 11⟩, 3⟩
def delivered9 : History := ⟨⟨2, 8, 11⟩, 9⟩

theorem same_record_opposite_decisions :
    Valid delivered3 ∧ Valid delivered9 ∧
    delivered3.record = delivered9.record ∧
    ¬ Authority.accepts delivered3 ∧ Authority.accepts delivered9 := by
  unfold Valid Authority.accepts Authority.acceptsWith
  refine ⟨?_, ?_, rfl, ?_, ?_⟩ <;> decide

theorem no_visible_rule :
    ¬ ∃ rule : Record → Prop, ∀ h : History, Valid h → (rule h.record ↔ Authority.accepts h) := by
  intro witness
  obtain ⟨rule, correct⟩ := witness
  obtain ⟨v3, v9, same, rejected, accepted⟩ := same_record_opposite_decisions
  apply rejected
  apply (correct delivered3 v3).mp
  rw [same]
  exact (correct delivered9 v9).mpr accepted

def filed13 : History := ⟨⟨2, 8, 13⟩, 9⟩

theorem late_negative_control :
    Valid filed13 ∧ ¬ Timely filed13.record ∧ ¬ Authority.accepts filed13 := by
  unfold Valid Timely Authority.accepts Authority.acceptsWith
  decide

/-- Changing only the delivery date within the initial probe menu cannot
    resolve the duration. Even a perfectly observed local difference is not
    sufficient evidence for either grace period. -/
theorem day11_indistinguishable (d : Nat) (hd : d = 3 ∨ d = 9) :
    let h : History := ⟨⟨2, 8, 11⟩, d⟩
    Authority.acceptsWith 2 h ↔ Authority.acceptsWith 3 h := by
  unfold Authority.acceptsWith
  rcases hd with rfl | rfl <;> decide

theorem day12_separates :
    let h : History := ⟨⟨2, 8, 12⟩, 9⟩
    Valid h ∧ ¬ Authority.acceptsWith 2 h ∧ Authority.acceptsWith 3 h := by
  unfold Valid Authority.acceptsWith
  decide

/-- An omitted policy passes every permitted early check in this local model. -/
theorem omitted_matches (d f : Nat) (hd : d = 3 ∨ d = 9) (hf : f = 11 ∨ f = 12) :
    let h : History := ⟨⟨2, 8, f⟩, d⟩
    Authority.acceptsWith 3 h ↔ Authority.acceptsWith 4 h := by
  unfold Authority.acceptsWith
  rcases hd with rfl | rfl <;> rcases hf with rfl | rfl <;> decide

theorem day13_reopens :
    ¬ Authority.acceptsWith 3 filed13 ∧ Authority.acceptsWith 4 filed13 := by
  unfold Authority.acceptsWith
  decide

end FictionalAppeal
