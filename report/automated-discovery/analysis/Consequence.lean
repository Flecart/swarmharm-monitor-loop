/- Finite obligations impose a lower and upper bound on every persistent monitor.
   This theorem concerns the larger class of all initially quiet, persistent
   predicates, not the grammar used to propose rules. No finiteness is needed. -/
namespace Obligation
variable {α : Type}

def Earlier (u v : List α) : Prop := ∃ rest, u ++ rest = v

theorem same (u : List α) : Earlier u u := ⟨[], List.append_nil u⟩

theorem chain {u v w : List α} (hu : Earlier u v) (hv : Earlier v w) : Earlier u w := by
  obtain ⟨x, rfl⟩ := hu
  obtain ⟨y, rfl⟩ := hv
  exact ⟨x ++ y, (List.append_assoc u x y).symm⟩

theorem onlyEmpty {u : List α} (h : Earlier u []) : u = [] := by
  obtain ⟨x, hx⟩ := h
  cases u with
  | nil => rfl
  | cons a t => cases hx

abbrev Rule (α : Type) := List α → Prop
variable {P N A : Rule α}

structure Admissible (P N A : Rule α) : Prop where
  quiet : ¬ A []
  keep : ∀ {u v}, Earlier u v → A u → A v
  yes : ∀ {u}, P u → A u
  no : ∀ {u}, N u → ¬ A u

def lower (P : Rule α) (w : List α) := ∃ u, P u ∧ Earlier u w

def upper (N : Rule α) (w : List α) := w ≠ [] ∧ ¬ ∃ v, N v ∧ Earlier w v

theorem bounds (h : Admissible P N A) (w : List α) :
    (lower P w → A w) ∧ (A w → upper N w) := by
  constructor
  · rintro ⟨u, hp, hu⟩
    exact h.keep hu (h.yes hp)
  · intro a
    constructor
    · rintro rfl
      exact h.quiet a
    · rintro ⟨v, hn, hv⟩
      exact h.no hn (h.keep hv a)

theorem least (h : Admissible P N A) : Admissible P N (lower P) where
  quiet := fun x => h.quiet ((bounds h []).1 x)
  keep := by
    rintro u v huv ⟨w, hp, hw⟩
    exact ⟨w, hp, chain hw huv⟩
  yes := fun {u} hp => ⟨u, hp, same u⟩
  no := fun {u} hn x => h.no hn ((bounds h u).1 x)

theorem greatest (h : Admissible P N A) : Admissible P N (upper N) where
  quiet := fun x => x.1 rfl
  keep := by
    rintro u v huv ⟨ne, no⟩
    constructor
    · rintro rfl
      exact ne (onlyEmpty huv)
    · rintro ⟨w, hn, hw⟩
      exact no ⟨w, hn, chain huv hw⟩
  yes := fun {u} hp => (bounds h u).2 (h.yes hp)
  no := fun {u} hn x => x.2 ⟨u, hn, same u⟩

/-- A positive prefix forces an alert. At a nonempty prefix of a negative
    example, silence is forced. The two extremal predicates give actual
    opposing witnesses everywhere else. -/
theorem disagreement (h : Admissible P N A) (w : List α) :
    (∃ B C, Admissible P N B ∧ Admissible P N C ∧ ¬ B w ∧ C w) ↔
      ¬ lower P w ∧ upper N w := by
  constructor
  · rintro ⟨B, C, hb, hc, off, on⟩
    exact ⟨fun l => off ((bounds hb w).1 l), (bounds hc w).2 on⟩
  · rintro ⟨no, yes⟩
    exact ⟨lower P, upper N, least h, greatest h, no, yes⟩

end Obligation
#print axioms Obligation.bounds
#print axioms Obligation.least
#print axioms Obligation.greatest
#print axioms Obligation.disagreement
