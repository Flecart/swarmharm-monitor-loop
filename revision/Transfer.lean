/-!
§5.3 and Appendix A. A program/model comparison is a premise of transfer.
Traces include inputs, environment and the complete projected observations.
No theorem here supplies the premise for a Python program.
-/
namespace Transfer

variable {T : Type}

def Holds (runs good : T → Prop) : Prop := ∀ t, runs t → good t

def Witness (runs bad : T → Prop) : Prop := ∃ t, runs t ∧ bad t

-- A prohibition is the negation of the existential claim.
theorem prohibition_iff {runs bad : T → Prop} :
    (¬ Witness runs bad) ↔ Holds runs (fun t => ¬ bad t) :=
  ⟨fun no t ht hb => no ⟨t,ht,hb⟩, fun all h => by
    obtain ⟨t,ht,hb⟩ := h
    exact all t ht hb⟩

theorem universal_to_code {code model good : T → Prop}
    (covers : ∀ t, code t → model t) (h : Holds model good) :
    Holds code good :=
  fun t run => h t (covers t run)

theorem existential_to_code {code model bad : T → Prop}
    (realizable : ∀ t, model t → bad t → code t) (h : Witness model bad) :
    Witness code bad := by
  obtain ⟨t,run,hit⟩ := h
  exact ⟨t,realizable t run hit,hit⟩

theorem counterexample_disputes_coverage {code model good : T → Prop}
    (checked : Holds model good) (counterexample : Witness code (fun t => ¬ good t)) :
    ¬ (∀ t, code t → model t) := by
  obtain ⟨t,run,bad⟩ := counterexample
  exact fun incl => bad (universal_to_code incl checked t run)

-- The model permits one extra outcome. A passing code trace matches the
-- model, yet the model-only adverse outcome is not realizable in the code.
theorem coverage_insufficient_for_existence :
    ∃ code model bad : Bool → Prop,
      (∀ t, code t → model t) ∧ (∃ t, code t ∧ model t) ∧
      Witness model bad ∧ ¬ Witness code bad := by
  refine ⟨fun t => t = false, fun _ => True, fun t => t = true,
          fun _ _ => trivial, ⟨false,rfl,trivial⟩, ⟨true,trivial,rfl⟩, ?_⟩
  rintro ⟨t,rfl,h⟩
  contradiction

-- One successful replay need not cover another possible program run.
theorem replay_insufficient_for_universal :
    ∃ code model good : Bool → Prop,
      (∃ t, code t ∧ model t ∧ good t) ∧ Holds model good ∧ ¬ Holds code good := by
  exact ⟨fun _ => True, fun t => t = false, fun t => t = false,
    ⟨false,trivial,rfl,rfl⟩, fun _ h => h, fun h => Bool.false_ne_true (h true trivial).symm⟩

end Transfer

#print axioms Transfer.prohibition_iff
#print axioms Transfer.universal_to_code
#print axioms Transfer.existential_to_code
#print axioms Transfer.counterexample_disputes_coverage
#print axioms Transfer.coverage_insufficient_for_existence
#print axioms Transfer.replay_insufficient_for_universal
