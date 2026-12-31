/- A generalization prompted by partition refinement on the two-label repair.
   Use the pinned Undo.lean. Public observations include current contents.
   The reverse direction needs just the one-operation continuation [undo]. -/
namespace Observable

def available (n : Nat) (s : State) : State :=
  (s.1, if s.1.length = n then none else s.2)

def observes (n : Nat) (s t : State) : Prop :=
  s.1 = t.1 ∧ ∀ w, run n false s w = run n false t w

theorem singleProbe (n : Nat) (s t : State)
    (visible : s.1 = t.1)
    (u : run n false s [.undo] = run n false t [.undo]) :
    available n s = available n t := by
  obtain ⟨q,x⟩ := s
  obtain ⟨r,y⟩ := t
  change q = r at visible
  subst r
  by_cases full : q.length = n
  · simp [available,full]
  · cases x <;> cases y <;> simp_all [available,run,step]

theorem iffAvailable (n : Nat) (pos : 0 < n) (s t : State) :
    observes n s t ↔ available n s = available n t := by
  constructor
  · rintro ⟨v,h⟩
    exact singleProbe n s t v (h [.undo])
  · intro h
    have sim : same n s t := by
      obtain ⟨q,x⟩ := s
      obtain ⟨r,y⟩ := t
      simp only [available,Prod.mk.injEq] at h
      obtain ⟨first,second⟩ := h
      subst r
      by_cases full : q.length = n
      · exact ⟨rfl,Or.inr full⟩
      · exact ⟨rfl,Or.inl (by simpa [full] using second)⟩
    refine ⟨sim.1,fun w => ?_⟩
    exact (equivalent n pos w s t sim).trans
      (equivalent n pos w t t ⟨rfl,Or.inl rfl⟩).symm

theorem necessary {Z : Type} (n : Nat) (pos : 0 < n) (z : State → Z)
    (sufficient : ∀ s t, z s = z t → observes n s t) (s t : State)
    (equal : z s = z t) : available n s = available n t :=
  (iffAvailable n pos s t).mp (sufficient s t equal)

theorem identityMatters (n : Nat) (pos : 0 < n) (x y : Nat) (hne : x ≠ y) :
    ¬ observes n ([], some x) ([], some y) := by
  rw [iffAvailable n pos]
  simp [available,Ne.symm (Nat.ne_of_gt pos),hne]

end Observable

#print axioms Observable.singleProbe
#print axioms Observable.iffAvailable
#print axioms Observable.necessary
#print axioms Observable.identityMatters
