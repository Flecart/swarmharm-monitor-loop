inductive Call where
  | push (x : Nat) | pop | undo
inductive Law where
  | bound | insert | retain | restore | keep
abbrev St := Prod (List Nat) (Option Nat)
abbrev Step := St -> Call -> Prod St Bool
def startQ : St := ([], none)
inductive Reach (f : Step) : St -> Prop where
  | init : Reach f startQ
  | advance {s : St} (a : Call) : Reach f s -> Reach f (f s a).1
def Base (n : Nat) (f : Step) : Prop :=
  And (Exists fun s : St => And (Reach f s)
    (And (s.1.length = n) s.1.Nodup)) (forall x xs z,
     Reach f (x :: xs, z) -> f (x :: xs,z) .pop = ((xs,some x),true))
def obey (n : Nat) (f : Step) (w : Law) : Prop :=
  forall s : St, Reach f s ->
    let xs := s.1
    let u := f s .undo
    match w with
    | .bound => xs.length <= n
    | .insert => forall y, xs.length < n ->
        And ((f s (.push y)).1.1 = xs ++ [y]) ((f s (.push y)).2 = true)
    | .retain => forall y, (f s (.push y)).1.2 = s.2
    | .restore => forall x, s.2 = some x ->
        And (u.2 = true) (u.1.1.contains x = true)
    | .keep => forall x, xs.contains x = true -> u.1.1.contains x = true
def five : Prop := forall n : Nat, 0 < n -> forall f, Base n f ->
  (forall w, obey n f w) -> False
def omitLaw (w : Law) : Prop := forall n : Nat, 0 < n ->
  Exists fun f => And (Base n f) (forall j, Not (j = w) -> obey n f j)
def omitBound : Prop := omitLaw .bound
def omitInsert : Prop := omitLaw .insert
def omitRetain : Prop := omitLaw .retain
def omitRestore : Prop := omitLaw .restore
def omitKeep : Prop := omitLaw .keep
inductive Mode where
  | onFill | onRefusal | retain
def policy (n : Nat) (m : Mode) : Step := fun s a =>
  let (xs,z) := s
  match a, xs, z with
  | .push y, _, _ =>
    if xs.length < n then
      let z' := match m with
        | .onFill => if xs.length + 1 = n then none else z
        | _ => z
      ((xs ++ [y],z'),true)
    else (s,false)
  | .pop, x :: ys, _ => ((ys,some x),true)
  | .undo, _, some x =>
    if xs.length < n then ((x :: xs,none),true)
    else match m with
      | .onRefusal => ((xs,none),false)
      | _ => (s,false)
  | _, _, _ => (s,false)
def logQ (f : Step) (s : St) : List Call -> List (Prod (List Nat) Bool)
  | [] => []
  | a :: rest =>
    let (v,b) := f s a
    (v.1,b) :: logQ f v rest
def sameLog : Prop := forall n : Nat, 0 < n -> forall (a b : Mode) h,
  logQ (policy n a) startQ h = logQ (policy n b) startQ h

namespace AppendixF

/- Choose an item strictly larger than all the old ones. -/
private theorem larger (xs : List Nat) : ∃ y, ∀ x ∈ xs, x < y := by
  induction xs with
  | nil => exact ⟨0,fun _ h => (List.not_mem_nil h).elim⟩
  | cons a xs ih =>
    obtain ⟨b,hb⟩ := ih
    refine ⟨a + b + 1, ?_⟩
    intro x h
    rcases List.mem_cons.mp h with rfl | rest
    · omega
    · have := hb x rest
      omega

private theorem fresh (xs : List Nat) : ∃ y, y ∉ xs := by
  obtain ⟨y,hy⟩ := larger xs
  exact ⟨y,fun h => Nat.lt_irrefl y (hy y h)⟩

/- The model chooses its own reachable full state. The proof constructs
   every subsequent call and applies each law at a reachable state only. -/
theorem five_checked : five := by
  intro n pos f base laws
  obtain ⟨⟨⟨items,z⟩,atFull,full,distinct⟩,pop⟩ := base
  change items.length = n at full
  change items.Nodup at distinct
  cases items with
  | nil => simp at full; omega
  | cons x xs =>
    obtain ⟨y,freshY⟩ := fresh (x :: xs)
    have smaller : xs.length < n := by rw [List.length_cons] at full; omega
    have popped : Reach f (xs,some x) := by
      have h := Reach.advance .pop atFull
      rw [pop _ _ _ atFull] at h
      exact h
    let filled := (f (xs,some x) (.push y)).1
    have before : Reach f filled := Reach.advance (.push y) popped
    have added : filled.1 = xs ++ [y] := (laws .insert _ popped y smaller).1
    have saved : filled.2 = some x := laws .retain _ popped y
    let after := (f filled .undo).1
    have reached : Reach f after := Reach.advance .undo before
    have bound : after.1.length ≤ n := laws .bound _ reached
    have restored : x ∈ after.1 :=
      List.contains_iff_mem.mp (laws .restore _ before x saved).2
    have kept : filled.1 ⊆ after.1 := by
      intro v hv
      exact List.contains_iff_mem.mp (laws .keep _ before v (List.contains_iff_mem.mpr hv))
    rw [added] at kept
    have included : y :: x :: xs ⊆ after.1 := by
      intro v hv
      rcases List.mem_cons.mp hv with rfl | rest
      · exact kept (List.mem_append.mpr (.inr (List.mem_singleton_self _)))
      rcases List.mem_cons.mp rest with rfl | inside
      · exact restored
      · exact kept (List.mem_append.mpr (.inl inside))
    have nodup : (y :: x :: xs).Nodup := List.nodup_cons.mpr ⟨freshY,distinct⟩
    have tooMany := nodup.length_le_of_subset included
    rw [List.length_cons, full] at tooMany
    omega

/- The five realizations in the table on page 14. The parameter w names
   the one promise that may be dropped. Successful undo consumes the record. -/
def witness (n : Nat) (w : Law) : Step := fun s a =>
  let (xs,z) := s
  match a with
  | .push y =>
    if xs.length < n then
      match w,z with
      | .insert,some _ =>
        if xs.length + 1 = n then (s,false) else ((xs ++ [y],z),true)
      | .retain,_ =>
        ((xs ++ [y],if xs.length + 1 = n then none else z),true)
      | _,_ => ((xs ++ [y],z),true)
    else (s,false)
  | .pop =>
    match xs with
    | [] => (s,false)
    | x :: ys => ((ys,some x),true)
  | .undo =>
    match z with
    | none => (s,false)
    | some x =>
      if xs.length < n then ((x :: xs,none),true)
      else
        match w with
        | .bound => ((x :: xs,none),true)
        | .keep => ((x :: xs.dropLast,none),true)
        | _ => (s,false)

/- All five can reach a full queue with pairwise distinct values, by
   pushing 0, ..., n-1 from reset without ever creating a saved record. -/
private theorem fill (n : Nat) (w : Law) (k : Nat) (le : k ≤ n) :
    Reach (witness n w) (List.range k,none) := by
  induction k with
  | zero => exact Reach.init
  | succ k ih =>
    have room : k < n := le
    have r := Reach.advance (.push k) (ih (Nat.le_of_lt room))
    have step : (witness n w (List.range k,none) (.push k)).1 =
        (List.range (k+1),none) := by
      cases w <;> simp [witness,room,List.range_succ]
    rw [step] at r
    exact r

theorem witness_base (n : Nat) (w : Law) : Base n (witness n w) := by
  exact ⟨⟨(List.range n,none),fill n w n (Nat.le_refl n),
    List.length_range,List.nodup_range⟩,fun _ _ _ _ => rfl⟩

/- Omitting Insert reserves a slot. Omitting Retain clears the record on
   filling that slot. In both cases a saved item always has room. -/
private def Inv (n : Nat) (w : Law) (s : St) : Prop :=
  match w with
  | .bound => True
  | .insert | .retain => s.1.length ≤ n ∧ (s.2 ≠ none → s.1.length < n)
  | .restore | .keep => s.1.length ≤ n

private theorem inv_step (n : Nat) (pos : 0 < n) (w : Law) (s : St) (a : Call)
    (h : Inv n w s) : Inv n w (witness n w s a).1 := by
  rcases s with ⟨xs,z⟩
  cases a with
  | pop =>
    cases xs <;> cases w <;> simp [witness, Inv] at h ⊢ <;> omega
  | push y =>
    by_cases room : xs.length < n
    · by_cases fills : xs.length + 1 = n <;>
        cases w <;> cases z <;> simp [witness, Inv, room, fills] at h ⊢ <;> omega
    · simpa [witness, room] using h
  | undo =>
    cases z with
    | none => exact h
    | some x =>
      by_cases room : xs.length < n <;> cases w <;>
        simp [witness, Inv, room] at h ⊢ <;> omega

private theorem invariant (n : Nat) (pos : 0 < n) (w : Law) (s : St)
    (r : Reach (witness n w) s) : Inv n w s := by
  induction r with
  | init => cases w <;> simp [Inv,startQ]
  | advance a _ ih => exact inv_step n pos w _ a ih

theorem other_laws (n : Nat) (pos : 0 < n) (w j : Law) (hne : j ≠ w) :
    obey n (witness n w) j := by
  rintro ⟨xs,z⟩ r
  have inv := invariant n pos w _ r
  cases j <;> dsimp only
  case bound =>
    change xs.length ≤ n
    cases w <;> simp [Inv] at * <;> omega
  case insert =>
    intro y room
    change xs.length < n at room
    cases w <;> simp [witness,room] at *
  case retain =>
    intro y
    by_cases room : xs.length < n
    · by_cases fills : xs.length + 1 = n <;>
        cases w <;> cases z <;> simp [witness, room, fills] at *
    · simp [witness, room]
  case restore =>
    intro x h
    change z = some x at h
    subst z
    by_cases room : xs.length < n <;>
      cases w <;> simp [Inv,witness,room] at *
  case keep =>
    intro x h
    change xs.contains x = true at h
    by_cases room : xs.length < n <;>
      cases w <;> cases z <;> simp [witness,room] at * <;> first | exact h | exact Or.inr h

theorem omit_checked (w : Law) : omitLaw w := by
  intro n pos
  exact ⟨witness n w,witness_base n w,other_laws n pos w⟩

theorem omitBound_checked : omitBound := omit_checked .bound
theorem omitInsert_checked : omitInsert := omit_checked .insert
theorem omitRetain_checked : omitRetain := omit_checked .retain
theorem omitRestore_checked : omitRestore := omit_checked .restore
theorem omitKeep_checked : omitKeep := omit_checked .keep

/- The hidden records must agree whenever a slot is free. If all slots
   are occupied, their contents cannot be inspected by a successful undo.
   The only call that frees a slot, pop, overwrites both records. -/
def Related (n : Nat) (s t : St) : Prop :=
  s.1 = t.1 ∧ (s.1.length < n → s.2 = t.2)

theorem one_call (n : Nat) (a b : Mode) (s t : St) (op : Call)
    (h : Related n s t) :
    (policy n a s op).2 = (policy n b t op).2 ∧
    Related n (policy n a s op).1 (policy n b t op).1 := by
  rcases s with ⟨xs,z⟩
  rcases t with ⟨ys,w⟩
  obtain ⟨rfl,saved⟩ := h
  change xs.length < n → z = w at saved
  cases op with
  | push y =>
    by_cases room : xs.length < n
    · have eq := saved room
      subst w
      by_cases fills : xs.length + 1 = n
      · cases a <;> cases b <;> simp [policy, Related, room, fills]
      · cases a <;> cases b <;> simp [policy, Related, room, fills]
    · simp [policy, Related, room]
  | pop =>
    cases xs with
    | nil => exact ⟨rfl,rfl,saved⟩
    | cons x xs => exact ⟨rfl,rfl,fun _ => rfl⟩
  | undo =>
    by_cases room : xs.length < n
    · have eq := saved room
      subst w
      cases z <;> simp [policy, Related, room]
    · cases z <;> cases w <;> cases a <;> cases b <;>
        simp [policy, Related, room]

theorem continuation (n : Nat) (a b : Mode) (h : List Call) (s t : St)
    (r : Related n s t) : logQ (policy n a) s h = logQ (policy n b) t h := by
  induction h generalizing s t with
  | nil => rfl
  | cons op rest ih =>
    obtain ⟨response,next⟩ := one_call n a b s t op r
    simp only [logQ,response,next.1,ih _ _ next]

theorem sameLog_checked : sameLog := by
  intro n _ a b h
  exact continuation n a b h startQ startQ ⟨rfl,fun _ => rfl⟩

end AppendixF

#print axioms AppendixF.five_checked
#print axioms AppendixF.omitBound_checked
#print axioms AppendixF.omitInsert_checked
#print axioms AppendixF.omitRetain_checked
#print axioms AppendixF.omitRestore_checked
#print axioms AppendixF.omitKeep_checked
#print axioms AppendixF.sameLog_checked
