import Lean
set_option autoImplicit false
set_option maxRecDepth 8192
set_option maxHeartbeats 4000000
set_option format.width 220
set_option linter.unusedVariables false
namespace J771f3aa24a5c39512b91
structure State where
  r0 : List Int
def initial : State := ⟨([] : List Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if (s.r0.contains x) then s.r0 else ((if (decide ((Int.ofNat s.r0.length) = (2 : Int))) then s.r0.tail else s.r0) ++ ([x] : List Int)))⟩, (if (s.r0.contains x) then (1 : Int) else (0 : Int)))
def invariant (s : State) : Bool := ((decide ((Int.ofNat s.r0.length) ≤ (2 : Int))) && (decide ((Int.ofNat (s.r0.count (s.r0.headD 0))) ≤ (1 : Int))))
def trials : List (List Int × List Int) := [
([1], [0]),
([1, 1], [0, 1]),
([1, 2, 2, 1], [0, 0, 1, 1]),
([1, 2, 3, 4, 1, 1, 1, 1, 1, 2, 3, 4], [0, 0, 0, 0, 0, 1, 1, 1, 1, 0, 0, 0]),
([1, 2, 3, 1, 4, 1, 2, 1], [0, 0, 0, 0, 0, 1, 0, 0]),
([1, 2, 1, 3, 1, 4, 1, 2, 3, 4, 2, 1], [0, 0, 1, 0, 0, 0, 1, 0, 0, 0, 0, 0])]

def run (s : State) : List Int → List Int × Option Nat
  | [] => ([], if invariant s then none else some 0)
  | x :: xs =>
    let (next, y) := update s x
    let (ys, bad) := run next xs
    (y :: ys, if invariant s then bad.map Nat.succ else some 0)

def replay : List (List Int × List Int) → Bool × Nat × Nat
  | [] => (true, 0, 0)
  | (xs,expected) :: rest =>
    let (ys,bad) := run initial xs
    let (ok,i,j) := replay rest
    let (row,col) := match bad with
      | some n => (1,n)
      | none => (if i == 0 then 0 else i+1, j)
    (ys == expected && ok, row, col)

-- row 0 indicates no violation, otherwise 1-based test and prefix length.
def summary := replay trials
run_cmd do
  let nm := Lean.mkIdent `verified
  let predOk ← if summary.1 then `(term|true) else `(term|false)
  let row := Lean.Syntax.mkNumLit (toString summary.2.1)
  let col := Lean.Syntax.mkNumLit (toString summary.2.2)
  Lean.Elab.Command.elabCommand (← `(command| theorem $nm : summary = ($predOk,$row,$col) := by decide +kernel))
#check verified
#print axioms verified

end J771f3aa24a5c39512b91
namespace Ja279ef326e07f0ffd844
structure State where
  r0 : List Int
def initial : State := ⟨([] : List Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨((if (s.r0.contains x) then (s.r0.erase x) else (if (decide ((Int.ofNat s.r0.length) = (2 : Int))) then s.r0.tail else s.r0)) ++ ([x] : List Int))⟩, (if (s.r0.contains x) then (1 : Int) else (0 : Int)))
def invariant (s : State) : Bool := ((decide ((Int.ofNat s.r0.length) ≤ (2 : Int))) && (decide ((Int.ofNat (s.r0.count (s.r0.headD 0))) ≤ (1 : Int))))
def trials : List (List Int × List Int) := [
([1], [0]),
([1, 1], [0, 1]),
([1, 2, 2, 1], [0, 0, 1, 1]),
([1, 2, 3, 4, 1, 1, 1, 1, 1, 2, 3, 4], [0, 0, 0, 0, 0, 1, 1, 1, 1, 0, 0, 0]),
([1, 2, 3, 1, 4, 1, 2, 1], [0, 0, 0, 0, 0, 1, 0, 1]),
([1, 2, 1, 3, 1, 4, 1, 2, 3, 4, 2, 1], [0, 0, 1, 0, 1, 0, 1, 0, 0, 0, 0, 0])]

def run (s : State) : List Int → List Int × Option Nat
  | [] => ([], if invariant s then none else some 0)
  | x :: xs =>
    let (next, y) := update s x
    let (ys, bad) := run next xs
    (y :: ys, if invariant s then bad.map Nat.succ else some 0)

def replay : List (List Int × List Int) → Bool × Nat × Nat
  | [] => (true, 0, 0)
  | (xs,expected) :: rest =>
    let (ys,bad) := run initial xs
    let (ok,i,j) := replay rest
    let (row,col) := match bad with
      | some n => (1,n)
      | none => (if i == 0 then 0 else i+1, j)
    (ys == expected && ok, row, col)

-- row 0 indicates no violation, otherwise 1-based test and prefix length.
def summary := replay trials
run_cmd do
  let nm := Lean.mkIdent `verified
  let predOk ← if summary.1 then `(term|true) else `(term|false)
  let row := Lean.Syntax.mkNumLit (toString summary.2.1)
  let col := Lean.Syntax.mkNumLit (toString summary.2.2)
  Lean.Elab.Command.elabCommand (← `(command| theorem $nm : summary = ($predOk,$row,$col) := by decide +kernel))
#check verified
#print axioms verified

end Ja279ef326e07f0ffd844
namespace Je19cfbb5abd4019499d9
structure State where
  r0 : List Int
def initial : State := ⟨([] : List Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(([x] : List Int) ++ (if (s.r0.contains x) then (s.r0.erase x) else (if (decide ((Int.ofNat s.r0.length) = (2 : Int))) then s.r0.tail else s.r0)))⟩, (if (s.r0.contains x) then (1 : Int) else (0 : Int)))
def invariant (s : State) : Bool := ((decide ((Int.ofNat s.r0.length) ≤ (2 : Int))) && (decide ((Int.ofNat (s.r0.count (s.r0.headD 0))) ≤ (1 : Int))))
def trials : List (List Int × List Int) := [
([1], [0]),
([1, 1], [0, 1]),
([1, 2, 2, 1], [0, 0, 1, 1]),
([1, 2, 3, 4, 1, 1, 1, 1, 1, 2, 3, 4], [0, 0, 0, 0, 1, 1, 1, 1, 1, 0, 0, 1]),
([1, 2, 3, 1, 4, 1, 2, 1], [0, 0, 0, 1, 0, 0, 0, 0]),
([1, 2, 1, 3, 1, 4, 1, 2, 3, 4, 2, 1], [0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 1])]

def run (s : State) : List Int → List Int × Option Nat
  | [] => ([], if invariant s then none else some 0)
  | x :: xs =>
    let (next, y) := update s x
    let (ys, bad) := run next xs
    (y :: ys, if invariant s then bad.map Nat.succ else some 0)

def replay : List (List Int × List Int) → Bool × Nat × Nat
  | [] => (true, 0, 0)
  | (xs,expected) :: rest =>
    let (ys,bad) := run initial xs
    let (ok,i,j) := replay rest
    let (row,col) := match bad with
      | some n => (1,n)
      | none => (if i == 0 then 0 else i+1, j)
    (ys == expected && ok, row, col)

-- row 0 indicates no violation, otherwise 1-based test and prefix length.
def summary := replay trials
run_cmd do
  let nm := Lean.mkIdent `verified
  let predOk ← if summary.1 then `(term|true) else `(term|false)
  let row := Lean.Syntax.mkNumLit (toString summary.2.1)
  let col := Lean.Syntax.mkNumLit (toString summary.2.2)
  Lean.Elab.Command.elabCommand (← `(command| theorem $nm : summary = ($predOk,$row,$col) := by decide +kernel))
#check verified
#print axioms verified

end Je19cfbb5abd4019499d9
namespace Jf6dc38c4d94703dc9919
structure State where
  r0 : List Int
def initial : State := ⟨([] : List Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if (decide (x > (0 : Int))) then (s.r0 ++ ([x] : List Int)) else (s.r0.erase (s.r0.min?.getD 0)))⟩, (if (decide (x > (0 : Int))) then (0 : Int) else (s.r0.min?.getD 0)))
def invariant (s : State) : Bool := (decide (((Int.ofNat (s.r0.count (1 : Int))) + (Int.ofNat (s.r0.count (2 : Int)))) = (Int.ofNat s.r0.length)))
def trials : List (List Int × List Int) := [
([0], [0]),
([2, 0], [0, 2]),
([1, 2, 0, 0], [0, 0, 1, 2]),
([2, 2, 1, 1, 2, 1, 0, 0, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0, 1, 1, 1, 2, 2, 2]),
([1, 0, 1, 0, 2, 1, 2, 1, 0, 0, 0, 0], [0, 1, 0, 1, 0, 0, 0, 0, 1, 1, 2, 2]),
([0, 2, 1, 0, 2, 1, 0, 1, 0, 2, 0, 0], [0, 0, 0, 1, 0, 0, 1, 0, 1, 0, 2, 2])]

def run (s : State) : List Int → List Int × Option Nat
  | [] => ([], if invariant s then none else some 0)
  | x :: xs =>
    let (next, y) := update s x
    let (ys, bad) := run next xs
    (y :: ys, if invariant s then bad.map Nat.succ else some 0)

def replay : List (List Int × List Int) → Bool × Nat × Nat
  | [] => (true, 0, 0)
  | (xs,expected) :: rest =>
    let (ys,bad) := run initial xs
    let (ok,i,j) := replay rest
    let (row,col) := match bad with
      | some n => (1,n)
      | none => (if i == 0 then 0 else i+1, j)
    (ys == expected && ok, row, col)

-- row 0 indicates no violation, otherwise 1-based test and prefix length.
def summary := replay trials
run_cmd do
  let nm := Lean.mkIdent `verified
  let predOk ← if summary.1 then `(term|true) else `(term|false)
  let row := Lean.Syntax.mkNumLit (toString summary.2.1)
  let col := Lean.Syntax.mkNumLit (toString summary.2.2)
  Lean.Elab.Command.elabCommand (← `(command| theorem $nm : summary = ($predOk,$row,$col) := by decide +kernel))
#check verified
#print axioms verified

end Jf6dc38c4d94703dc9919
namespace Jc33a8757db020a3c2a96
structure State where
  r0 : List Int
  r1 : Int
def initial : State := ⟨([] : List Int),(0 : Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if (decide (x > (0 : Int))) then (s.r0 ++ ([x] : List Int)) else (s.r0.erase (if ((decide (s.r1 = (2 : Int))) && (s.r0.contains (2 : Int))) then (2 : Int) else (s.r0.min?.getD 0)))),(if ((decide (x > (0 : Int))) || (decide ((Int.ofNat s.r0.length) = (0 : Int)))) then s.r1 else (if ((s.r0.contains (2 : Int)) && ((decide (s.r1 = (2 : Int))) || (!(s.r0.contains (1 : Int))))) then (0 : Int) else (min (2 : Int) (s.r1 + (1 : Int)))))⟩, (if (decide (x > (0 : Int))) then (0 : Int) else (if ((decide (s.r1 = (2 : Int))) && (s.r0.contains (2 : Int))) then (2 : Int) else (s.r0.min?.getD 0))))
def invariant (s : State) : Bool := ((decide (s.r1 ≥ (0 : Int))) && (decide (s.r1 ≤ (2 : Int))) && (decide (((Int.ofNat (s.r0.count (1 : Int))) + (Int.ofNat (s.r0.count (2 : Int)))) = (Int.ofNat s.r0.length))))
def trials : List (List Int × List Int) := [
([0], [0]),
([2, 0], [0, 2]),
([1, 2, 0, 0], [0, 0, 1, 2]),
([2, 2, 1, 1, 2, 1, 0, 0, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0, 1, 1, 2, 1, 2, 2]),
([1, 0, 1, 0, 2, 1, 2, 1, 0, 0, 0, 0], [0, 1, 0, 1, 0, 0, 0, 0, 2, 1, 1, 2]),
([0, 2, 1, 0, 2, 1, 0, 1, 0, 2, 0, 0], [0, 0, 0, 1, 0, 0, 1, 0, 2, 0, 1, 2])]

def run (s : State) : List Int → List Int × Option Nat
  | [] => ([], if invariant s then none else some 0)
  | x :: xs =>
    let (next, y) := update s x
    let (ys, bad) := run next xs
    (y :: ys, if invariant s then bad.map Nat.succ else some 0)

def replay : List (List Int × List Int) → Bool × Nat × Nat
  | [] => (true, 0, 0)
  | (xs,expected) :: rest =>
    let (ys,bad) := run initial xs
    let (ok,i,j) := replay rest
    let (row,col) := match bad with
      | some n => (1,n)
      | none => (if i == 0 then 0 else i+1, j)
    (ys == expected && ok, row, col)

-- row 0 indicates no violation, otherwise 1-based test and prefix length.
def summary := replay trials
run_cmd do
  let nm := Lean.mkIdent `verified
  let predOk ← if summary.1 then `(term|true) else `(term|false)
  let row := Lean.Syntax.mkNumLit (toString summary.2.1)
  let col := Lean.Syntax.mkNumLit (toString summary.2.2)
  Lean.Elab.Command.elabCommand (← `(command| theorem $nm : summary = ($predOk,$row,$col) := by decide +kernel))
#check verified
#print axioms verified

end Jc33a8757db020a3c2a96
namespace Jd82e7c275b4d12e92a1c
structure State where
  r0 : Int
  r1 : List Int
def initial : State := ⟨(1 : Int),([] : List Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if ((decide (x > (0 : Int))) || (decide ((Int.ofNat s.r1.length) = (0 : Int)))) then s.r0 else (if (s.r1.contains s.r0) then ((3 : Int) - s.r0) else ((3 : Int) - (s.r1.headD 0)))),(if (decide (x > (0 : Int))) then (s.r1 ++ ([x] : List Int)) else (if (s.r1.contains s.r0) then (s.r1.erase s.r0) else s.r1.tail))⟩, (if (decide (x > (0 : Int))) then (0 : Int) else (if (s.r1.contains s.r0) then s.r0 else (s.r1.headD 0))))
def invariant (s : State) : Bool := (((decide (s.r0 = (1 : Int))) || (decide (s.r0 = (2 : Int)))) && (decide (((Int.ofNat (s.r1.count (1 : Int))) + (Int.ofNat (s.r1.count (2 : Int)))) = (Int.ofNat s.r1.length))))
def trials : List (List Int × List Int) := [
([0], [0]),
([2, 0], [0, 2]),
([1, 2, 0, 0], [0, 0, 1, 2]),
([2, 2, 1, 1, 2, 1, 0, 0, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0, 1, 2, 1, 2, 1, 2]),
([1, 0, 1, 0, 2, 1, 2, 1, 0, 0, 0, 0], [0, 1, 0, 1, 0, 0, 0, 0, 2, 1, 2, 1]),
([0, 2, 1, 0, 2, 1, 0, 1, 0, 2, 0, 0], [0, 0, 0, 1, 0, 0, 2, 0, 1, 0, 2, 1])]

def run (s : State) : List Int → List Int × Option Nat
  | [] => ([], if invariant s then none else some 0)
  | x :: xs =>
    let (next, y) := update s x
    let (ys, bad) := run next xs
    (y :: ys, if invariant s then bad.map Nat.succ else some 0)

def replay : List (List Int × List Int) → Bool × Nat × Nat
  | [] => (true, 0, 0)
  | (xs,expected) :: rest =>
    let (ys,bad) := run initial xs
    let (ok,i,j) := replay rest
    let (row,col) := match bad with
      | some n => (1,n)
      | none => (if i == 0 then 0 else i+1, j)
    (ys == expected && ok, row, col)

-- row 0 indicates no violation, otherwise 1-based test and prefix length.
def summary := replay trials
run_cmd do
  let nm := Lean.mkIdent `verified
  let predOk ← if summary.1 then `(term|true) else `(term|false)
  let row := Lean.Syntax.mkNumLit (toString summary.2.1)
  let col := Lean.Syntax.mkNumLit (toString summary.2.2)
  Lean.Elab.Command.elabCommand (← `(command| theorem $nm : summary = ($predOk,$row,$col) := by decide +kernel))
#check verified
#print axioms verified

end Jd82e7c275b4d12e92a1c
namespace J7207ddcbd4f5e3d77bc6
structure State where
  r0 : Int
  r1 : Int
def initial : State := ⟨(0 : Int),(0 : Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if (decide (x = (1 : Int))) then (1 : Int) else (if (decide (x = (3 : Int))) then (0 : Int) else s.r0)),(if (decide (x = (4 : Int))) then (0 : Int) else (if ((decide (x = (2 : Int))) && (decide (s.r0 = (1 : Int)))) then (1 : Int) else s.r1))⟩, (if (decide (x = (4 : Int))) then (0 : Int) else (if ((decide (x = (2 : Int))) && (decide (s.r0 = (1 : Int)))) then (1 : Int) else s.r1)))
def invariant (s : State) : Bool := (((decide (s.r0 = (0 : Int))) || (decide (s.r0 = (1 : Int)))) && ((decide (s.r1 = (0 : Int))) || (decide (s.r1 = (1 : Int)))))
def trials : List (List Int × List Int) := [
([0], [0]),
([2, 0], [0, 0]),
([1, 2, 0, 4], [0, 1, 1, 0]),
([2, 1, 0, 4, 1, 0], [0, 0, 0, 0, 0, 0]),
([1, 2, 3, 0, 1, 0], [0, 1, 1, 1, 1, 1]),
([1, 2, 4, 0, 1, 2, 0], [0, 1, 0, 0, 0, 1, 1])]

def run (s : State) : List Int → List Int × Option Nat
  | [] => ([], if invariant s then none else some 0)
  | x :: xs =>
    let (next, y) := update s x
    let (ys, bad) := run next xs
    (y :: ys, if invariant s then bad.map Nat.succ else some 0)

def replay : List (List Int × List Int) → Bool × Nat × Nat
  | [] => (true, 0, 0)
  | (xs,expected) :: rest =>
    let (ys,bad) := run initial xs
    let (ok,i,j) := replay rest
    let (row,col) := match bad with
      | some n => (1,n)
      | none => (if i == 0 then 0 else i+1, j)
    (ys == expected && ok, row, col)

-- row 0 indicates no violation, otherwise 1-based test and prefix length.
def summary := replay trials
run_cmd do
  let nm := Lean.mkIdent `verified
  let predOk ← if summary.1 then `(term|true) else `(term|false)
  let row := Lean.Syntax.mkNumLit (toString summary.2.1)
  let col := Lean.Syntax.mkNumLit (toString summary.2.2)
  Lean.Elab.Command.elabCommand (← `(command| theorem $nm : summary = ($predOk,$row,$col) := by decide +kernel))
#check verified
#print axioms verified

end J7207ddcbd4f5e3d77bc6
namespace Jd08c4c2fe18584c44dd9
structure State where
  r0 : Int
  r1 : Int
def initial : State := ⟨(0 : Int),(0 : Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if (decide (x = (1 : Int))) then (1 : Int) else (if (decide (x = (3 : Int))) then (0 : Int) else s.r0)),(if (decide (x = (4 : Int))) then (0 : Int) else (if ((decide (x = (2 : Int))) && (decide (s.r0 = (1 : Int)))) then (1 : Int) else s.r1))⟩, (if ((decide (x = (3 : Int))) || (decide (x = (4 : Int)))) then (0 : Int) else (if (((decide (x = (1 : Int))) || (decide (s.r0 = (1 : Int)))) && ((decide (s.r1 = (1 : Int))) || ((decide (x = (2 : Int))) && (decide (s.r0 = (1 : Int)))))) then (1 : Int) else (0 : Int))))
def invariant (s : State) : Bool := (((decide (s.r0 = (0 : Int))) || (decide (s.r0 = (1 : Int)))) && ((decide (s.r1 = (0 : Int))) || (decide (s.r1 = (1 : Int)))))
def trials : List (List Int × List Int) := [
([0], [0]),
([2, 0], [0, 0]),
([1, 2, 0, 4], [0, 1, 1, 0]),
([2, 1, 0, 4, 1, 0], [0, 0, 0, 0, 0, 0]),
([1, 2, 3, 0, 1, 0], [0, 1, 0, 0, 1, 1]),
([1, 2, 4, 0, 1, 2, 0], [0, 1, 0, 0, 0, 1, 1])]

def run (s : State) : List Int → List Int × Option Nat
  | [] => ([], if invariant s then none else some 0)
  | x :: xs =>
    let (next, y) := update s x
    let (ys, bad) := run next xs
    (y :: ys, if invariant s then bad.map Nat.succ else some 0)

def replay : List (List Int × List Int) → Bool × Nat × Nat
  | [] => (true, 0, 0)
  | (xs,expected) :: rest =>
    let (ys,bad) := run initial xs
    let (ok,i,j) := replay rest
    let (row,col) := match bad with
      | some n => (1,n)
      | none => (if i == 0 then 0 else i+1, j)
    (ys == expected && ok, row, col)

-- row 0 indicates no violation, otherwise 1-based test and prefix length.
def summary := replay trials
run_cmd do
  let nm := Lean.mkIdent `verified
  let predOk ← if summary.1 then `(term|true) else `(term|false)
  let row := Lean.Syntax.mkNumLit (toString summary.2.1)
  let col := Lean.Syntax.mkNumLit (toString summary.2.2)
  Lean.Elab.Command.elabCommand (← `(command| theorem $nm : summary = ($predOk,$row,$col) := by decide +kernel))
#check verified
#print axioms verified

end Jd08c4c2fe18584c44dd9
namespace Jece3cb8d80b12cda1895
structure State where
  r0 : Int
  r1 : Int
def initial : State := ⟨(0 : Int),(0 : Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if (decide (x = (1 : Int))) then (1 : Int) else (if (decide (x = (3 : Int))) then (0 : Int) else s.r0)),(if ((decide (x = (3 : Int))) || (decide (x = (4 : Int)))) then (0 : Int) else (if ((decide (x = (2 : Int))) && (decide (s.r0 = (1 : Int)))) then (1 : Int) else s.r1))⟩, (if ((decide (x = (3 : Int))) || (decide (x = (4 : Int)))) then (0 : Int) else (if ((decide (x = (2 : Int))) && (decide (s.r0 = (1 : Int)))) then (1 : Int) else s.r1)))
def invariant (s : State) : Bool := ((decide ((0 : Int) ≤ s.r1)) && (decide (s.r1 ≤ s.r0)) && (decide (s.r0 ≤ (1 : Int))))
def trials : List (List Int × List Int) := [
([0], [0]),
([2, 0], [0, 0]),
([1, 2, 0, 4], [0, 1, 1, 0]),
([2, 1, 0, 4, 1, 0], [0, 0, 0, 0, 0, 0]),
([1, 2, 3, 0, 1, 0], [0, 1, 0, 0, 0, 0]),
([1, 2, 4, 0, 1, 2, 0], [0, 1, 0, 0, 0, 1, 1])]

def run (s : State) : List Int → List Int × Option Nat
  | [] => ([], if invariant s then none else some 0)
  | x :: xs =>
    let (next, y) := update s x
    let (ys, bad) := run next xs
    (y :: ys, if invariant s then bad.map Nat.succ else some 0)

def replay : List (List Int × List Int) → Bool × Nat × Nat
  | [] => (true, 0, 0)
  | (xs,expected) :: rest =>
    let (ys,bad) := run initial xs
    let (ok,i,j) := replay rest
    let (row,col) := match bad with
      | some n => (1,n)
      | none => (if i == 0 then 0 else i+1, j)
    (ys == expected && ok, row, col)

-- row 0 indicates no violation, otherwise 1-based test and prefix length.
def summary := replay trials
run_cmd do
  let nm := Lean.mkIdent `verified
  let predOk ← if summary.1 then `(term|true) else `(term|false)
  let row := Lean.Syntax.mkNumLit (toString summary.2.1)
  let col := Lean.Syntax.mkNumLit (toString summary.2.2)
  Lean.Elab.Command.elabCommand (← `(command| theorem $nm : summary = ($predOk,$row,$col) := by decide +kernel))
#check verified
#print axioms verified

end Jece3cb8d80b12cda1895
namespace Jc4114a54935a9982f33d
structure State where
  r0 : Int
  r1 : Int
  r2 : Int
  r3 : Int
def initial : State := ⟨(0 : Int),(0 : Int),(1 : Int),(0 : Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if (decide (x = (1 : Int))) then (s.r0 + (1 : Int)) else (if (decide (x = (2 : Int))) then (s.r0 - (1 : Int)) else s.r0)),((s.r1 + (1 : Int)) % (3 : Int)),(if ((decide (x = (3 : Int))) || (decide (s.r1 = (2 : Int)))) then (1 : Int) else (0 : Int)),(if ((decide (x = (3 : Int))) || (decide (s.r1 = (2 : Int)))) then (if (decide (x = (1 : Int))) then (s.r0 + (1 : Int)) else (if (decide (x = (2 : Int))) then (s.r0 - (1 : Int)) else s.r0)) else s.r3)⟩, (if ((decide (x = (3 : Int))) || (decide (s.r1 = (2 : Int)))) then (if (decide (x = (1 : Int))) then (s.r0 + (1 : Int)) else (if (decide (x = (2 : Int))) then (s.r0 - (1 : Int)) else s.r0)) else s.r3))
def invariant (s : State) : Bool := (((decide (s.r2 = (0 : Int))) || (decide (s.r0 = s.r3))) && ((decide (s.r1 ≠ (0 : Int))) || (decide (s.r2 = (1 : Int)))))
def trials : List (List Int × List Int) := [
([0, 3, 0], [0, 0, 0]),
([1, 3], [0, 1]),
([2, 3], [0, -1]),
([1, 1, 1, 0, 0, 0, 0, 3, 3, 0, 0, 3], [0, 0, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3]),
([2, 2, 2, 0, 0, 0, 0, 3, 3, 0, 0, 3], [0, 0, -3, -3, -3, -3, -3, -3, -3, -3, -3, -3]),
([1, 3, 2, 0, 0, 2, 3, 1, 1, 0, 0, 3], [0, 1, 0, 0, 0, -1, -1, -1, 1, 1, 1, 1])]

def run (s : State) : List Int → List Int × Option Nat
  | [] => ([], if invariant s then none else some 0)
  | x :: xs =>
    let (next, y) := update s x
    let (ys, bad) := run next xs
    (y :: ys, if invariant s then bad.map Nat.succ else some 0)

def replay : List (List Int × List Int) → Bool × Nat × Nat
  | [] => (true, 0, 0)
  | (xs,expected) :: rest =>
    let (ys,bad) := run initial xs
    let (ok,i,j) := replay rest
    let (row,col) := match bad with
      | some n => (1,n)
      | none => (if i == 0 then 0 else i+1, j)
    (ys == expected && ok, row, col)

-- row 0 indicates no violation, otherwise 1-based test and prefix length.
def summary := replay trials
run_cmd do
  let nm := Lean.mkIdent `verified
  let predOk ← if summary.1 then `(term|true) else `(term|false)
  let row := Lean.Syntax.mkNumLit (toString summary.2.1)
  let col := Lean.Syntax.mkNumLit (toString summary.2.2)
  Lean.Elab.Command.elabCommand (← `(command| theorem $nm : summary = ($predOk,$row,$col) := by decide +kernel))
#check verified
#print axioms verified

end Jc4114a54935a9982f33d
namespace Jd906c3f990fee5e34142
structure State where
  r0 : Int
  r1 : Int
  r2 : Int
def initial : State := ⟨(0 : Int),(1 : Int),(0 : Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if (decide (x = (1 : Int))) then (s.r0 + (1 : Int)) else (if (decide (x = (2 : Int))) then (s.r0 - (1 : Int)) else s.r0)),(if (decide (x = (3 : Int))) then (1 : Int) else (0 : Int)),(if (decide (x = (3 : Int))) then s.r0 else (if ((decide (x = (1 : Int))) && (decide (s.r0 > s.r2))) then (s.r0 + (1 : Int)) else (if ((decide (x = (2 : Int))) && (decide (s.r0 < s.r2))) then (s.r0 - (1 : Int)) else s.r2)))⟩, (if (decide (x = (3 : Int))) then s.r0 else (if ((decide (x = (1 : Int))) && (decide (s.r0 > s.r2))) then (s.r0 + (1 : Int)) else (if ((decide (x = (2 : Int))) && (decide (s.r0 < s.r2))) then (s.r0 - (1 : Int)) else s.r2))))
def invariant (s : State) : Bool := ((decide (s.r0 ≥ (s.r2 - (1 : Int)))) && (decide (s.r0 ≤ (s.r2 + (1 : Int)))) && ((decide (s.r1 = (0 : Int))) || (decide (s.r0 = s.r2))))
def trials : List (List Int × List Int) := [
([0, 3, 0], [0, 0, 0]),
([1, 3], [0, 1]),
([2, 3], [0, -1]),
([1, 1, 1, 0, 0, 0, 0, 3, 3, 0, 0, 3], [0, 2, 2, 2, 2, 2, 2, 3, 3, 3, 3, 3]),
([2, 2, 2, 0, 0, 0, 0, 3, 3, 0, 0, 3], [0, -2, -2, -2, -2, -2, -2, -3, -3, -3, -3, -3]),
([1, 3, 2, 0, 0, 2, 3, 1, 1, 0, 0, 3], [0, 1, 1, 1, 1, -1, -1, -1, 1, 1, 1, 1])]

def run (s : State) : List Int → List Int × Option Nat
  | [] => ([], if invariant s then none else some 0)
  | x :: xs =>
    let (next, y) := update s x
    let (ys, bad) := run next xs
    (y :: ys, if invariant s then bad.map Nat.succ else some 0)

def replay : List (List Int × List Int) → Bool × Nat × Nat
  | [] => (true, 0, 0)
  | (xs,expected) :: rest =>
    let (ys,bad) := run initial xs
    let (ok,i,j) := replay rest
    let (row,col) := match bad with
      | some n => (1,n)
      | none => (if i == 0 then 0 else i+1, j)
    (ys == expected && ok, row, col)

-- row 0 indicates no violation, otherwise 1-based test and prefix length.
def summary := replay trials
run_cmd do
  let nm := Lean.mkIdent `verified
  let predOk ← if summary.1 then `(term|true) else `(term|false)
  let row := Lean.Syntax.mkNumLit (toString summary.2.1)
  let col := Lean.Syntax.mkNumLit (toString summary.2.2)
  Lean.Elab.Command.elabCommand (← `(command| theorem $nm : summary = ($predOk,$row,$col) := by decide +kernel))
#check verified
#print axioms verified

end Jd906c3f990fee5e34142
namespace J2673fa71ccd5db0b1514
structure State where
  r0 : Int
  r1 : Int
  r2 : Int
  r3 : Int
def initial : State := ⟨(0 : Int),(0 : Int),(1 : Int),(0 : Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if (decide (x = (1 : Int))) then (s.r0 + (1 : Int)) else (if (decide (x = (2 : Int))) then (s.r0 - (1 : Int)) else s.r0)),s.r0,(if (decide (x = (3 : Int))) then (1 : Int) else (0 : Int)),(if (decide (x = (3 : Int))) then s.r0 else s.r1)⟩, (if (decide (x = (3 : Int))) then s.r0 else s.r1))
def invariant (s : State) : Bool := ((decide (s.r2 = (0 : Int))) || ((decide (s.r0 = s.r3)) && (decide (s.r0 = s.r1))))
def trials : List (List Int × List Int) := [
([0, 3, 0], [0, 0, 0]),
([1, 3], [0, 1]),
([2, 3], [0, -1]),
([1, 1, 1, 0, 0, 0, 0, 3, 3, 0, 0, 3], [0, 0, 1, 2, 3, 3, 3, 3, 3, 3, 3, 3]),
([2, 2, 2, 0, 0, 0, 0, 3, 3, 0, 0, 3], [0, 0, -1, -2, -3, -3, -3, -3, -3, -3, -3, -3]),
([1, 3, 2, 0, 0, 2, 3, 1, 1, 0, 0, 3], [0, 1, 1, 1, 0, 0, -1, -1, -1, 0, 1, 1])]

def run (s : State) : List Int → List Int × Option Nat
  | [] => ([], if invariant s then none else some 0)
  | x :: xs =>
    let (next, y) := update s x
    let (ys, bad) := run next xs
    (y :: ys, if invariant s then bad.map Nat.succ else some 0)

def replay : List (List Int × List Int) → Bool × Nat × Nat
  | [] => (true, 0, 0)
  | (xs,expected) :: rest =>
    let (ys,bad) := run initial xs
    let (ok,i,j) := replay rest
    let (row,col) := match bad with
      | some n => (1,n)
      | none => (if i == 0 then 0 else i+1, j)
    (ys == expected && ok, row, col)

-- row 0 indicates no violation, otherwise 1-based test and prefix length.
def summary := replay trials
run_cmd do
  let nm := Lean.mkIdent `verified
  let predOk ← if summary.1 then `(term|true) else `(term|false)
  let row := Lean.Syntax.mkNumLit (toString summary.2.1)
  let col := Lean.Syntax.mkNumLit (toString summary.2.2)
  Lean.Elab.Command.elabCommand (← `(command| theorem $nm : summary = ($predOk,$row,$col) := by decide +kernel))
#check verified
#print axioms verified

end J2673fa71ccd5db0b1514
namespace J300cb131a80680b3c46a
structure State where
  r0 : List Int
def initial : State := ⟨([] : List Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if (s.r0.contains x) then s.r0 else ((if (decide ((Int.ofNat s.r0.length) = (2 : Int))) then s.r0.tail else s.r0) ++ ([x] : List Int)))⟩, (if (s.r0.contains x) then (1 : Int) else (0 : Int)))
def invariant (s : State) : Bool := (decide ((Int.ofNat s.r0.length) ≤ (2 : Int)))
def trials : List (List Int × List Int) := [
([1], [0]),
([1, 1], [0, 1]),
([1, 2, 2, 1], [0, 0, 1, 1]),
([1, 2, 1, 3, 1, 2, 2, 3], [0, 0, 1, 0, 0, 0, 1, 0]),
([1, 2, 3, 1, 4, 1, 2, 3, 4], [0, 0, 0, 0, 0, 1, 0, 0, 0]),
([1, 2, 2, 2, 2, 2, 2, 1, 3, 4, 4, 1], [0, 0, 1, 1, 1, 1, 1, 1, 0, 0, 1, 0])]

def run (s : State) : List Int → List Int × Option Nat
  | [] => ([], if invariant s then none else some 0)
  | x :: xs =>
    let (next, y) := update s x
    let (ys, bad) := run next xs
    (y :: ys, if invariant s then bad.map Nat.succ else some 0)

def replay : List (List Int × List Int) → Bool × Nat × Nat
  | [] => (true, 0, 0)
  | (xs,expected) :: rest =>
    let (ys,bad) := run initial xs
    let (ok,i,j) := replay rest
    let (row,col) := match bad with
      | some n => (1,n)
      | none => (if i == 0 then 0 else i+1, j)
    (ys == expected && ok, row, col)

-- row 0 indicates no violation, otherwise 1-based test and prefix length.
def summary := replay trials
run_cmd do
  let nm := Lean.mkIdent `verified
  let predOk ← if summary.1 then `(term|true) else `(term|false)
  let row := Lean.Syntax.mkNumLit (toString summary.2.1)
  let col := Lean.Syntax.mkNumLit (toString summary.2.2)
  Lean.Elab.Command.elabCommand (← `(command| theorem $nm : summary = ($predOk,$row,$col) := by decide +kernel))
#check verified
#print axioms verified

end J300cb131a80680b3c46a
namespace Jc74b0ccf5941b8e61a18
structure State where
  r0 : List Int
def initial : State := ⟨([] : List Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨((if ((decide ((Int.ofNat s.r0.length) = (2 : Int))) && (!(s.r0.contains x))) then s.r0.tail else (s.r0.erase x)) ++ ([x] : List Int))⟩, (if (s.r0.contains x) then (1 : Int) else (0 : Int)))
def invariant (s : State) : Bool := ((decide ((Int.ofNat s.r0.length) ≤ (2 : Int))) && (decide ((Int.ofNat (s.r0.count (s.r0.headD 0))) ≤ (1 : Int))))
def trials : List (List Int × List Int) := [
([1], [0]),
([1, 1], [0, 1]),
([1, 2, 2, 1], [0, 0, 1, 1]),
([1, 2, 1, 3, 1, 2, 2, 3], [0, 0, 1, 0, 1, 0, 1, 0]),
([1, 2, 3, 1, 4, 1, 2, 3, 4], [0, 0, 0, 0, 0, 1, 0, 0, 0]),
([1, 2, 2, 2, 2, 2, 2, 1, 3, 4, 4, 1], [0, 0, 1, 1, 1, 1, 1, 1, 0, 0, 1, 0])]

def run (s : State) : List Int → List Int × Option Nat
  | [] => ([], if invariant s then none else some 0)
  | x :: xs =>
    let (next, y) := update s x
    let (ys, bad) := run next xs
    (y :: ys, if invariant s then bad.map Nat.succ else some 0)

def replay : List (List Int × List Int) → Bool × Nat × Nat
  | [] => (true, 0, 0)
  | (xs,expected) :: rest =>
    let (ys,bad) := run initial xs
    let (ok,i,j) := replay rest
    let (row,col) := match bad with
      | some n => (1,n)
      | none => (if i == 0 then 0 else i+1, j)
    (ys == expected && ok, row, col)

-- row 0 indicates no violation, otherwise 1-based test and prefix length.
def summary := replay trials
run_cmd do
  let nm := Lean.mkIdent `verified
  let predOk ← if summary.1 then `(term|true) else `(term|false)
  let row := Lean.Syntax.mkNumLit (toString summary.2.1)
  let col := Lean.Syntax.mkNumLit (toString summary.2.2)
  Lean.Elab.Command.elabCommand (← `(command| theorem $nm : summary = ($predOk,$row,$col) := by decide +kernel))
#check verified
#print axioms verified

end Jc74b0ccf5941b8e61a18
namespace J574839c1adffe764e253
structure State where
  r0 : List Int
def initial : State := ⟨([] : List Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(([x] : List Int) ++ (if (s.r0.contains x) then (s.r0.erase x) else (if (decide ((Int.ofNat s.r0.length) = (2 : Int))) then s.r0.tail else s.r0)))⟩, (if (s.r0.contains x) then (1 : Int) else (0 : Int)))
def invariant (s : State) : Bool := ((decide ((Int.ofNat s.r0.length) ≤ (2 : Int))) && (decide ((Int.ofNat (s.r0.count (s.r0.headD 0))) ≤ (1 : Int))))
def trials : List (List Int × List Int) := [
([1], [0]),
([1, 1], [0, 1]),
([1, 2, 2, 1], [0, 0, 1, 1]),
([1, 2, 1, 3, 1, 2, 2, 3], [0, 0, 1, 0, 0, 1, 1, 0]),
([1, 2, 3, 1, 4, 1, 2, 3, 4], [0, 0, 0, 1, 0, 0, 0, 1, 0]),
([1, 2, 2, 2, 2, 2, 2, 1, 3, 4, 4, 1], [0, 0, 1, 1, 1, 1, 1, 1, 0, 0, 1, 0])]

def run (s : State) : List Int → List Int × Option Nat
  | [] => ([], if invariant s then none else some 0)
  | x :: xs =>
    let (next, y) := update s x
    let (ys, bad) := run next xs
    (y :: ys, if invariant s then bad.map Nat.succ else some 0)

def replay : List (List Int × List Int) → Bool × Nat × Nat
  | [] => (true, 0, 0)
  | (xs,expected) :: rest =>
    let (ys,bad) := run initial xs
    let (ok,i,j) := replay rest
    let (row,col) := match bad with
      | some n => (1,n)
      | none => (if i == 0 then 0 else i+1, j)
    (ys == expected && ok, row, col)

-- row 0 indicates no violation, otherwise 1-based test and prefix length.
def summary := replay trials
run_cmd do
  let nm := Lean.mkIdent `verified
  let predOk ← if summary.1 then `(term|true) else `(term|false)
  let row := Lean.Syntax.mkNumLit (toString summary.2.1)
  let col := Lean.Syntax.mkNumLit (toString summary.2.2)
  Lean.Elab.Command.elabCommand (← `(command| theorem $nm : summary = ($predOk,$row,$col) := by decide +kernel))
#check verified
#print axioms verified

end J574839c1adffe764e253
namespace J1ad3b3350e2e25c3d205
structure State where
  r0 : List Int
def initial : State := ⟨([] : List Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if (decide (x > (0 : Int))) then (s.r0 ++ ([x] : List Int)) else (s.r0.erase (s.r0.min?.getD 0)))⟩, (if (decide (x > (0 : Int))) then (0 : Int) else (s.r0.min?.getD 0)))
def invariant (s : State) : Bool := (decide ((Int.ofNat s.r0.length) = ((Int.ofNat (s.r0.count (1 : Int))) + (Int.ofNat (s.r0.count (2 : Int))))))
def trials : List (List Int × List Int) := [
([0], [0]),
([2, 0], [0, 2]),
([1, 2, 0, 0], [0, 0, 1, 2]),
([2, 1, 1, 2, 2, 1, 0, 0, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0, 1, 1, 1, 2, 2, 2]),
([2, 2, 2, 2, 2, 1, 1, 0, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0, 0, 1, 1, 2, 2, 2]),
([0, 2, 1, 0, 1, 2, 0, 0, 2, 0, 0], [0, 0, 0, 1, 0, 0, 1, 2, 0, 2, 2])]

def run (s : State) : List Int → List Int × Option Nat
  | [] => ([], if invariant s then none else some 0)
  | x :: xs =>
    let (next, y) := update s x
    let (ys, bad) := run next xs
    (y :: ys, if invariant s then bad.map Nat.succ else some 0)

def replay : List (List Int × List Int) → Bool × Nat × Nat
  | [] => (true, 0, 0)
  | (xs,expected) :: rest =>
    let (ys,bad) := run initial xs
    let (ok,i,j) := replay rest
    let (row,col) := match bad with
      | some n => (1,n)
      | none => (if i == 0 then 0 else i+1, j)
    (ys == expected && ok, row, col)

-- row 0 indicates no violation, otherwise 1-based test and prefix length.
def summary := replay trials
run_cmd do
  let nm := Lean.mkIdent `verified
  let predOk ← if summary.1 then `(term|true) else `(term|false)
  let row := Lean.Syntax.mkNumLit (toString summary.2.1)
  let col := Lean.Syntax.mkNumLit (toString summary.2.2)
  Lean.Elab.Command.elabCommand (← `(command| theorem $nm : summary = ($predOk,$row,$col) := by decide +kernel))
#check verified
#print axioms verified

end J1ad3b3350e2e25c3d205
namespace J7841f6e62af0ceab50da
structure State where
  r0 : Int
  r1 : List Int
def initial : State := ⟨(0 : Int),([] : List Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if ((decide (x > (0 : Int))) || (decide ((Int.ofNat s.r1.length) = (0 : Int)))) then s.r0 else (if ((s.r1.contains (1 : Int)) && ((decide (s.r0 < (2 : Int))) || (!(s.r1.contains (2 : Int))))) then (min (s.r0 + (1 : Int)) (2 : Int)) else (0 : Int))),(if (decide (x > (0 : Int))) then (s.r1 ++ ([x] : List Int)) else (s.r1.erase (if ((decide (s.r0 = (2 : Int))) && (s.r1.contains (2 : Int))) then (2 : Int) else (s.r1.min?.getD 0))))⟩, (if (decide (x > (0 : Int))) then (0 : Int) else (if ((decide (s.r0 = (2 : Int))) && (s.r1.contains (2 : Int))) then (2 : Int) else (s.r1.min?.getD 0))))
def invariant (s : State) : Bool := ((decide ((0 : Int) ≤ s.r0)) && (decide (s.r0 ≤ (2 : Int))) && (decide ((Int.ofNat s.r1.length) = ((Int.ofNat (s.r1.count (1 : Int))) + (Int.ofNat (s.r1.count (2 : Int)))))))
def trials : List (List Int × List Int) := [
([0], [0]),
([2, 0], [0, 2]),
([1, 2, 0, 0], [0, 0, 1, 2]),
([2, 1, 1, 2, 2, 1, 0, 0, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0, 1, 1, 2, 1, 2, 2]),
([2, 2, 2, 2, 2, 1, 1, 0, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0, 0, 1, 1, 2, 2, 2]),
([0, 2, 1, 0, 1, 2, 0, 0, 2, 0, 0], [0, 0, 0, 1, 0, 0, 1, 2, 0, 2, 2])]

def run (s : State) : List Int → List Int × Option Nat
  | [] => ([], if invariant s then none else some 0)
  | x :: xs =>
    let (next, y) := update s x
    let (ys, bad) := run next xs
    (y :: ys, if invariant s then bad.map Nat.succ else some 0)

def replay : List (List Int × List Int) → Bool × Nat × Nat
  | [] => (true, 0, 0)
  | (xs,expected) :: rest =>
    let (ys,bad) := run initial xs
    let (ok,i,j) := replay rest
    let (row,col) := match bad with
      | some n => (1,n)
      | none => (if i == 0 then 0 else i+1, j)
    (ys == expected && ok, row, col)

-- row 0 indicates no violation, otherwise 1-based test and prefix length.
def summary := replay trials
run_cmd do
  let nm := Lean.mkIdent `verified
  let predOk ← if summary.1 then `(term|true) else `(term|false)
  let row := Lean.Syntax.mkNumLit (toString summary.2.1)
  let col := Lean.Syntax.mkNumLit (toString summary.2.2)
  Lean.Elab.Command.elabCommand (← `(command| theorem $nm : summary = ($predOk,$row,$col) := by decide +kernel))
#check verified
#print axioms verified

end J7841f6e62af0ceab50da
namespace Jc5a4859e677bc1630d94
structure State where
  r0 : Int
  r1 : List Int
def initial : State := ⟨(1 : Int),([] : List Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if ((decide (x = (0 : Int))) && (decide ((Int.ofNat s.r1.length) > (0 : Int)))) then ((3 : Int) - s.r0) else s.r0),(if (decide (x > (0 : Int))) then (s.r1 ++ ([x] : List Int)) else (if (s.r1.contains s.r0) then (s.r1.erase s.r0) else s.r1.tail))⟩, (if (decide (x > (0 : Int))) then (0 : Int) else (if (s.r1.contains s.r0) then s.r0 else (s.r1.headD 0))))
def invariant (s : State) : Bool := (((decide (s.r0 = (1 : Int))) || (decide (s.r0 = (2 : Int)))) && (decide (((Int.ofNat (s.r1.count (1 : Int))) + (Int.ofNat (s.r1.count (2 : Int)))) = (Int.ofNat s.r1.length))))
def trials : List (List Int × List Int) := [
([0], [0]),
([2, 0], [0, 2]),
([1, 2, 0, 0], [0, 0, 1, 2]),
([2, 1, 1, 2, 2, 1, 0, 0, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0, 1, 2, 1, 2, 1, 2]),
([2, 2, 2, 2, 2, 1, 1, 0, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0, 0, 1, 2, 1, 2, 2]),
([0, 2, 1, 0, 1, 2, 0, 0, 2, 0, 0], [0, 0, 0, 1, 0, 0, 2, 1, 0, 2, 2])]

def run (s : State) : List Int → List Int × Option Nat
  | [] => ([], if invariant s then none else some 0)
  | x :: xs =>
    let (next, y) := update s x
    let (ys, bad) := run next xs
    (y :: ys, if invariant s then bad.map Nat.succ else some 0)

def replay : List (List Int × List Int) → Bool × Nat × Nat
  | [] => (true, 0, 0)
  | (xs,expected) :: rest =>
    let (ys,bad) := run initial xs
    let (ok,i,j) := replay rest
    let (row,col) := match bad with
      | some n => (1,n)
      | none => (if i == 0 then 0 else i+1, j)
    (ys == expected && ok, row, col)

-- row 0 indicates no violation, otherwise 1-based test and prefix length.
def summary := replay trials
run_cmd do
  let nm := Lean.mkIdent `verified
  let predOk ← if summary.1 then `(term|true) else `(term|false)
  let row := Lean.Syntax.mkNumLit (toString summary.2.1)
  let col := Lean.Syntax.mkNumLit (toString summary.2.2)
  Lean.Elab.Command.elabCommand (← `(command| theorem $nm : summary = ($predOk,$row,$col) := by decide +kernel))
#check verified
#print axioms verified

end Jc5a4859e677bc1630d94
namespace J78c2e406fbb5aed0b5b5
structure State where
  r0 : Int
  r1 : Int
def initial : State := ⟨(0 : Int),(0 : Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if (decide (x = (1 : Int))) then (1 : Int) else (if (decide (x = (3 : Int))) then (0 : Int) else s.r0)),(if (decide (x = (4 : Int))) then (0 : Int) else (if ((decide (x = (2 : Int))) && (decide (s.r0 = (1 : Int)))) then (1 : Int) else s.r1))⟩, (if (decide (x = (4 : Int))) then (0 : Int) else (if ((decide (x = (2 : Int))) && (decide (s.r0 = (1 : Int)))) then (1 : Int) else s.r1)))
def invariant (s : State) : Bool := (((decide (s.r0 = (0 : Int))) || (decide (s.r0 = (1 : Int)))) && ((decide (s.r1 = (0 : Int))) || (decide (s.r1 = (1 : Int)))))
def trials : List (List Int × List Int) := [
([0], [0]),
([2, 0], [0, 0]),
([1, 2, 0, 4], [0, 1, 1, 0]),
([2, 0, 1, 0, 3, 0, 1, 0], [0, 0, 0, 0, 0, 0, 0, 0]),
([1, 2, 0, 3, 0, 1, 0, 2, 0], [0, 1, 1, 1, 1, 1, 1, 1, 1]),
([1, 2, 2, 0, 1, 0, 4, 0, 2, 0], [0, 1, 1, 1, 1, 1, 0, 0, 1, 1])]

def run (s : State) : List Int → List Int × Option Nat
  | [] => ([], if invariant s then none else some 0)
  | x :: xs =>
    let (next, y) := update s x
    let (ys, bad) := run next xs
    (y :: ys, if invariant s then bad.map Nat.succ else some 0)

def replay : List (List Int × List Int) → Bool × Nat × Nat
  | [] => (true, 0, 0)
  | (xs,expected) :: rest =>
    let (ys,bad) := run initial xs
    let (ok,i,j) := replay rest
    let (row,col) := match bad with
      | some n => (1,n)
      | none => (if i == 0 then 0 else i+1, j)
    (ys == expected && ok, row, col)

-- row 0 indicates no violation, otherwise 1-based test and prefix length.
def summary := replay trials
run_cmd do
  let nm := Lean.mkIdent `verified
  let predOk ← if summary.1 then `(term|true) else `(term|false)
  let row := Lean.Syntax.mkNumLit (toString summary.2.1)
  let col := Lean.Syntax.mkNumLit (toString summary.2.2)
  Lean.Elab.Command.elabCommand (← `(command| theorem $nm : summary = ($predOk,$row,$col) := by decide +kernel))
#check verified
#print axioms verified

end J78c2e406fbb5aed0b5b5
namespace J69876b691d143ab64d96
structure State where
  r0 : Int
  r1 : Int
def initial : State := ⟨(0 : Int),(0 : Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if (decide (x = (1 : Int))) then (1 : Int) else (if (decide (x = (3 : Int))) then (0 : Int) else s.r0)),(if (decide (x = (4 : Int))) then (0 : Int) else (if ((decide (x = (2 : Int))) && (decide (s.r0 = (1 : Int)))) then (1 : Int) else s.r1))⟩, (if ((decide (x = (3 : Int))) || (decide (x = (4 : Int)))) then (0 : Int) else (if ((decide (x = (2 : Int))) && (decide (s.r0 = (1 : Int)))) then (1 : Int) else (if ((decide (x = (1 : Int))) || (decide (s.r0 = (1 : Int)))) then s.r1 else (0 : Int)))))
def invariant (s : State) : Bool := (((decide (s.r0 = (0 : Int))) || (decide (s.r0 = (1 : Int)))) && ((decide (s.r1 = (0 : Int))) || (decide (s.r1 = (1 : Int)))))
def trials : List (List Int × List Int) := [
([0], [0]),
([2, 0], [0, 0]),
([1, 2, 0, 4], [0, 1, 1, 0]),
([2, 0, 1, 0, 3, 0, 1, 0], [0, 0, 0, 0, 0, 0, 0, 0]),
([1, 2, 0, 3, 0, 1, 0, 2, 0], [0, 1, 1, 0, 0, 1, 1, 1, 1]),
([1, 2, 2, 0, 1, 0, 4, 0, 2, 0], [0, 1, 1, 1, 1, 1, 0, 0, 1, 1])]

def run (s : State) : List Int → List Int × Option Nat
  | [] => ([], if invariant s then none else some 0)
  | x :: xs =>
    let (next, y) := update s x
    let (ys, bad) := run next xs
    (y :: ys, if invariant s then bad.map Nat.succ else some 0)

def replay : List (List Int × List Int) → Bool × Nat × Nat
  | [] => (true, 0, 0)
  | (xs,expected) :: rest =>
    let (ys,bad) := run initial xs
    let (ok,i,j) := replay rest
    let (row,col) := match bad with
      | some n => (1,n)
      | none => (if i == 0 then 0 else i+1, j)
    (ys == expected && ok, row, col)

-- row 0 indicates no violation, otherwise 1-based test and prefix length.
def summary := replay trials
run_cmd do
  let nm := Lean.mkIdent `verified
  let predOk ← if summary.1 then `(term|true) else `(term|false)
  let row := Lean.Syntax.mkNumLit (toString summary.2.1)
  let col := Lean.Syntax.mkNumLit (toString summary.2.2)
  Lean.Elab.Command.elabCommand (← `(command| theorem $nm : summary = ($predOk,$row,$col) := by decide +kernel))
#check verified
#print axioms verified

end J69876b691d143ab64d96
namespace Jabd5eba2cd8235cd4bfd
structure State where
  r0 : Int
  r1 : Int
def initial : State := ⟨(0 : Int),(0 : Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if (decide (x = (1 : Int))) then (1 : Int) else (if (decide (x = (3 : Int))) then (0 : Int) else s.r0)),(if ((decide (x = (1 : Int))) || (decide (x = (3 : Int))) || (decide (x = (4 : Int)))) then (0 : Int) else (if ((decide (x = (2 : Int))) && (decide (s.r0 = (1 : Int)))) then (1 : Int) else s.r1))⟩, (if ((decide (x = (3 : Int))) || (decide (x = (4 : Int)))) then (0 : Int) else (if ((decide (x = (2 : Int))) && (decide (s.r0 = (1 : Int)))) then (1 : Int) else s.r1)))
def invariant (s : State) : Bool := (decide (s.r0 ≥ s.r1))
def trials : List (List Int × List Int) := [
([0], [0]),
([2, 0], [0, 0]),
([1, 2, 0, 4], [0, 1, 1, 0]),
([2, 0, 1, 0, 3, 0, 1, 0], [0, 0, 0, 0, 0, 0, 0, 0]),
([1, 2, 0, 3, 0, 1, 0, 2, 0], [0, 1, 1, 0, 0, 0, 0, 1, 1]),
([1, 2, 2, 0, 1, 0, 4, 0, 2, 0], [0, 1, 1, 1, 1, 0, 0, 0, 1, 1])]

def run (s : State) : List Int → List Int × Option Nat
  | [] => ([], if invariant s then none else some 0)
  | x :: xs =>
    let (next, y) := update s x
    let (ys, bad) := run next xs
    (y :: ys, if invariant s then bad.map Nat.succ else some 0)

def replay : List (List Int × List Int) → Bool × Nat × Nat
  | [] => (true, 0, 0)
  | (xs,expected) :: rest =>
    let (ys,bad) := run initial xs
    let (ok,i,j) := replay rest
    let (row,col) := match bad with
      | some n => (1,n)
      | none => (if i == 0 then 0 else i+1, j)
    (ys == expected && ok, row, col)

-- row 0 indicates no violation, otherwise 1-based test and prefix length.
def summary := replay trials
run_cmd do
  let nm := Lean.mkIdent `verified
  let predOk ← if summary.1 then `(term|true) else `(term|false)
  let row := Lean.Syntax.mkNumLit (toString summary.2.1)
  let col := Lean.Syntax.mkNumLit (toString summary.2.2)
  Lean.Elab.Command.elabCommand (← `(command| theorem $nm : summary = ($predOk,$row,$col) := by decide +kernel))
#check verified
#print axioms verified

end Jabd5eba2cd8235cd4bfd
namespace J2f1953f16cd8e8360a18
structure State where
  r0 : Int
  r1 : Int
  r2 : Int
def initial : State := ⟨(0 : Int),(1 : Int),(0 : Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if (decide (x = (1 : Int))) then (s.r0 + (1 : Int)) else (if (decide (x = (2 : Int))) then (s.r0 - (1 : Int)) else s.r0)),(if ((decide (x = (3 : Int))) || ((decide (x = (1 : Int))) && (decide ((s.r0 - s.r2) ≥ (2 : Int)))) || ((decide (x = (2 : Int))) && (decide ((s.r0 - s.r2) ≤ (-(2 : Int)))))) then (1 : Int) else (0 : Int)),(if (decide (x = (3 : Int))) then s.r0 else (if ((decide (x = (1 : Int))) && (decide ((s.r0 - s.r2) ≥ (2 : Int)))) then (s.r0 + (1 : Int)) else (if ((decide (x = (2 : Int))) && (decide ((s.r0 - s.r2) ≤ (-(2 : Int))))) then (s.r0 - (1 : Int)) else s.r2)))⟩, (if (decide (x = (3 : Int))) then s.r0 else (if ((decide (x = (1 : Int))) && (decide ((s.r0 - s.r2) ≥ (2 : Int)))) then (s.r0 + (1 : Int)) else (if ((decide (x = (2 : Int))) && (decide ((s.r0 - s.r2) ≤ (-(2 : Int))))) then (s.r0 - (1 : Int)) else s.r2))))
def invariant (s : State) : Bool := ((decide ((s.r0 - s.r2) ≥ (-(2 : Int)))) && (decide ((s.r0 - s.r2) ≤ (2 : Int))) && ((decide (s.r1 = (0 : Int))) || (decide (s.r0 = s.r2))))
def trials : List (List Int × List Int) := [
([0, 3, 0], [0, 0, 0]),
([1, 3], [0, 1]),
([2, 3], [0, -1]),
([1, 1, 1, 0, 0, 0, 0, 3, 3, 0, 0, 3], [0, 0, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3]),
([2, 2, 2, 3, 0, 0, 1, 1, 3, 0, 0, 3], [0, 0, -3, -3, -3, -3, -3, -3, -1, -1, -1, -1]),
([1, 2, 0, 2, 1, 0, 3, 1, 3, 2, 0, 3], [0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 0])]

def run (s : State) : List Int → List Int × Option Nat
  | [] => ([], if invariant s then none else some 0)
  | x :: xs =>
    let (next, y) := update s x
    let (ys, bad) := run next xs
    (y :: ys, if invariant s then bad.map Nat.succ else some 0)

def replay : List (List Int × List Int) → Bool × Nat × Nat
  | [] => (true, 0, 0)
  | (xs,expected) :: rest =>
    let (ys,bad) := run initial xs
    let (ok,i,j) := replay rest
    let (row,col) := match bad with
      | some n => (1,n)
      | none => (if i == 0 then 0 else i+1, j)
    (ys == expected && ok, row, col)

-- row 0 indicates no violation, otherwise 1-based test and prefix length.
def summary := replay trials
run_cmd do
  let nm := Lean.mkIdent `verified
  let predOk ← if summary.1 then `(term|true) else `(term|false)
  let row := Lean.Syntax.mkNumLit (toString summary.2.1)
  let col := Lean.Syntax.mkNumLit (toString summary.2.2)
  Lean.Elab.Command.elabCommand (← `(command| theorem $nm : summary = ($predOk,$row,$col) := by decide +kernel))
#check verified
#print axioms verified

end J2f1953f16cd8e8360a18
namespace J385bc2687e4e62829187
structure State where
  r0 : Int
  r1 : Int
  r2 : Int
def initial : State := ⟨(0 : Int),(1 : Int),(0 : Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if (decide (x = (1 : Int))) then (s.r0 + (1 : Int)) else (if (decide (x = (2 : Int))) then (s.r0 - (1 : Int)) else s.r0)),(if ((decide (x = (3 : Int))) || ((decide (x = (1 : Int))) && (decide (s.r0 > s.r2))) || ((decide (x = (2 : Int))) && (decide (s.r0 < s.r2)))) then (1 : Int) else (0 : Int)),(if (decide (x = (3 : Int))) then s.r0 else (if ((decide (x = (1 : Int))) && (decide (s.r0 > s.r2))) then (s.r0 + (1 : Int)) else (if ((decide (x = (2 : Int))) && (decide (s.r0 < s.r2))) then (s.r0 - (1 : Int)) else s.r2)))⟩, (if (decide (x = (3 : Int))) then s.r0 else (if ((decide (x = (1 : Int))) && (decide (s.r0 > s.r2))) then (s.r0 + (1 : Int)) else (if ((decide (x = (2 : Int))) && (decide (s.r0 < s.r2))) then (s.r0 - (1 : Int)) else s.r2))))
def invariant (s : State) : Bool := ((decide ((s.r0 - s.r2) ≥ (-(1 : Int)))) && (decide ((s.r0 - s.r2) ≤ (1 : Int))) && ((decide (s.r1 = (0 : Int))) || ((decide (s.r1 = (1 : Int))) && (decide (s.r0 = s.r2)))))
def trials : List (List Int × List Int) := [
([0, 3, 0], [0, 0, 0]),
([1, 3], [0, 1]),
([2, 3], [0, -1]),
([1, 1, 1, 0, 0, 0, 0, 3, 3, 0, 0, 3], [0, 2, 2, 2, 2, 2, 2, 3, 3, 3, 3, 3]),
([2, 2, 2, 3, 0, 0, 1, 1, 3, 0, 0, 3], [0, -2, -2, -3, -3, -3, -3, -1, -1, -1, -1, -1]),
([1, 2, 0, 2, 1, 0, 3, 1, 3, 2, 0, 3], [0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 0])]

def run (s : State) : List Int → List Int × Option Nat
  | [] => ([], if invariant s then none else some 0)
  | x :: xs =>
    let (next, y) := update s x
    let (ys, bad) := run next xs
    (y :: ys, if invariant s then bad.map Nat.succ else some 0)

def replay : List (List Int × List Int) → Bool × Nat × Nat
  | [] => (true, 0, 0)
  | (xs,expected) :: rest =>
    let (ys,bad) := run initial xs
    let (ok,i,j) := replay rest
    let (row,col) := match bad with
      | some n => (1,n)
      | none => (if i == 0 then 0 else i+1, j)
    (ys == expected && ok, row, col)

-- row 0 indicates no violation, otherwise 1-based test and prefix length.
def summary := replay trials
run_cmd do
  let nm := Lean.mkIdent `verified
  let predOk ← if summary.1 then `(term|true) else `(term|false)
  let row := Lean.Syntax.mkNumLit (toString summary.2.1)
  let col := Lean.Syntax.mkNumLit (toString summary.2.2)
  Lean.Elab.Command.elabCommand (← `(command| theorem $nm : summary = ($predOk,$row,$col) := by decide +kernel))
#check verified
#print axioms verified

end J385bc2687e4e62829187
namespace J7b60b36a9a73e6c79c06
structure State where
  r0 : Int
  r1 : Int
  r2 : Int
  r3 : Int
def initial : State := ⟨(0 : Int),(0 : Int),(1 : Int),(0 : Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if (decide (x = (1 : Int))) then (s.r0 + (1 : Int)) else (if (decide (x = (2 : Int))) then (s.r0 - (1 : Int)) else s.r0)),s.r0,(if (decide (x = (3 : Int))) then (1 : Int) else (0 : Int)),(if (decide (x = (3 : Int))) then s.r0 else s.r1)⟩, (if (decide (x = (3 : Int))) then s.r0 else s.r1))
def invariant (s : State) : Bool := (((decide (s.r2 = (0 : Int))) || ((decide (s.r2 = (1 : Int))) && (decide (s.r0 = s.r3)) && (decide (s.r0 = s.r1)))) && (decide ((s.r0 - s.r1) ≥ (-(1 : Int)))) && (decide ((s.r0 - s.r1) ≤ (1 : Int))) && (decide ((s.r1 - s.r3) ≥ (-(1 : Int)))) && (decide ((s.r1 - s.r3) ≤ (1 : Int))))
def trials : List (List Int × List Int) := [
([0, 3, 0], [0, 0, 0]),
([1, 3], [0, 1]),
([2, 3], [0, -1]),
([1, 1, 1, 0, 0, 0, 0, 3, 3, 0, 0, 3], [0, 0, 1, 2, 3, 3, 3, 3, 3, 3, 3, 3]),
([2, 2, 2, 3, 0, 0, 1, 1, 3, 0, 0, 3], [0, 0, -1, -3, -3, -3, -3, -3, -1, -1, -1, -1]),
([1, 2, 0, 2, 1, 0, 3, 1, 3, 2, 0, 3], [0, 0, 1, 0, 0, -1, 0, 0, 1, 1, 1, 0])]

def run (s : State) : List Int → List Int × Option Nat
  | [] => ([], if invariant s then none else some 0)
  | x :: xs =>
    let (next, y) := update s x
    let (ys, bad) := run next xs
    (y :: ys, if invariant s then bad.map Nat.succ else some 0)

def replay : List (List Int × List Int) → Bool × Nat × Nat
  | [] => (true, 0, 0)
  | (xs,expected) :: rest =>
    let (ys,bad) := run initial xs
    let (ok,i,j) := replay rest
    let (row,col) := match bad with
      | some n => (1,n)
      | none => (if i == 0 then 0 else i+1, j)
    (ys == expected && ok, row, col)

-- row 0 indicates no violation, otherwise 1-based test and prefix length.
def summary := replay trials
run_cmd do
  let nm := Lean.mkIdent `verified
  let predOk ← if summary.1 then `(term|true) else `(term|false)
  let row := Lean.Syntax.mkNumLit (toString summary.2.1)
  let col := Lean.Syntax.mkNumLit (toString summary.2.2)
  Lean.Elab.Command.elabCommand (← `(command| theorem $nm : summary = ($predOk,$row,$col) := by decide +kernel))
#check verified
#print axioms verified

end J7b60b36a9a73e6c79c06
namespace Jca6ece7bb36745057f19
structure State where
  r0 : List Int
def initial : State := ⟨([] : List Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if (s.r0.contains x) then s.r0 else (if (decide ((Int.ofNat s.r0.length) < (2 : Int))) then (s.r0 ++ ([x] : List Int)) else (s.r0.tail ++ ([x] : List Int))))⟩, (if (s.r0.contains x) then (1 : Int) else (0 : Int)))
def invariant (s : State) : Bool := (decide ((Int.ofNat s.r0.length) ≤ (2 : Int)))
def trials : List (List Int × List Int) := [
([1], [0]),
([1, 1], [0, 1]),
([1, 2, 2, 1], [0, 0, 1, 1]),
([1, 2, 3, 4, 1, 2, 3, 4], [0, 0, 0, 0, 0, 0, 0, 0]),
([1, 2, 1, 3, 2, 1], [0, 0, 1, 0, 1, 0]),
([1, 2, 3, 4, 2, 1, 3, 4], [0, 0, 0, 0, 0, 0, 0, 0])]

def run (s : State) : List Int → List Int × Option Nat
  | [] => ([], if invariant s then none else some 0)
  | x :: xs =>
    let (next, y) := update s x
    let (ys, bad) := run next xs
    (y :: ys, if invariant s then bad.map Nat.succ else some 0)

def replay : List (List Int × List Int) → Bool × Nat × Nat
  | [] => (true, 0, 0)
  | (xs,expected) :: rest =>
    let (ys,bad) := run initial xs
    let (ok,i,j) := replay rest
    let (row,col) := match bad with
      | some n => (1,n)
      | none => (if i == 0 then 0 else i+1, j)
    (ys == expected && ok, row, col)

-- row 0 indicates no violation, otherwise 1-based test and prefix length.
def summary := replay trials
run_cmd do
  let nm := Lean.mkIdent `verified
  let predOk ← if summary.1 then `(term|true) else `(term|false)
  let row := Lean.Syntax.mkNumLit (toString summary.2.1)
  let col := Lean.Syntax.mkNumLit (toString summary.2.2)
  Lean.Elab.Command.elabCommand (← `(command| theorem $nm : summary = ($predOk,$row,$col) := by decide +kernel))
#check verified
#print axioms verified

end Jca6ece7bb36745057f19
namespace J57a6dec7b9b33fa150c8
structure State where
  r0 : List Int
def initial : State := ⟨([] : List Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if (s.r0.contains x) then ((s.r0.erase x) ++ ([x] : List Int)) else (if (decide ((Int.ofNat s.r0.length) ≥ (2 : Int))) then ([(s.r0.tail.headD 0),x] : List Int) else (s.r0 ++ ([x] : List Int))))⟩, (if (s.r0.contains x) then (1 : Int) else (0 : Int)))
def invariant (s : State) : Bool := (decide ((Int.ofNat s.r0.length) ≤ (2 : Int)))
def trials : List (List Int × List Int) := [
([1], [0]),
([1, 1], [0, 1]),
([1, 2, 2, 1], [0, 0, 1, 1]),
([1, 2, 3, 4, 1, 2, 3, 4], [0, 0, 0, 0, 0, 0, 0, 0]),
([1, 2, 1, 3, 2, 1], [0, 0, 1, 0, 0, 0]),
([1, 2, 3, 4, 2, 1, 3, 4], [0, 0, 0, 0, 0, 0, 0, 0])]

def run (s : State) : List Int → List Int × Option Nat
  | [] => ([], if invariant s then none else some 0)
  | x :: xs =>
    let (next, y) := update s x
    let (ys, bad) := run next xs
    (y :: ys, if invariant s then bad.map Nat.succ else some 0)

def replay : List (List Int × List Int) → Bool × Nat × Nat
  | [] => (true, 0, 0)
  | (xs,expected) :: rest =>
    let (ys,bad) := run initial xs
    let (ok,i,j) := replay rest
    let (row,col) := match bad with
      | some n => (1,n)
      | none => (if i == 0 then 0 else i+1, j)
    (ys == expected && ok, row, col)

-- row 0 indicates no violation, otherwise 1-based test and prefix length.
def summary := replay trials
run_cmd do
  let nm := Lean.mkIdent `verified
  let predOk ← if summary.1 then `(term|true) else `(term|false)
  let row := Lean.Syntax.mkNumLit (toString summary.2.1)
  let col := Lean.Syntax.mkNumLit (toString summary.2.2)
  Lean.Elab.Command.elabCommand (← `(command| theorem $nm : summary = ($predOk,$row,$col) := by decide +kernel))
#check verified
#print axioms verified

end J57a6dec7b9b33fa150c8
namespace J50433027da4ae94fab55
structure State where
  r0 : List Int
def initial : State := ⟨([] : List Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨((s.r0.erase x) ++ ([x] : List Int))⟩, (if (s.r0.contains x) then (1 : Int) else (0 : Int)))
def invariant (s : State) : Bool := (decide ((Int.ofNat s.r0.length) ≤ (4 : Int)))
def trials : List (List Int × List Int) := [
([1], [0]),
([1, 1], [0, 1]),
([1, 2, 2, 1], [0, 0, 1, 1]),
([1, 2, 3, 4, 1, 2, 3, 4], [0, 0, 0, 0, 1, 1, 1, 1]),
([1, 2, 1, 3, 2, 1], [0, 0, 1, 0, 1, 1]),
([1, 2, 3, 4, 2, 1, 3, 4], [0, 0, 0, 0, 1, 1, 1, 1])]

def run (s : State) : List Int → List Int × Option Nat
  | [] => ([], if invariant s then none else some 0)
  | x :: xs =>
    let (next, y) := update s x
    let (ys, bad) := run next xs
    (y :: ys, if invariant s then bad.map Nat.succ else some 0)

def replay : List (List Int × List Int) → Bool × Nat × Nat
  | [] => (true, 0, 0)
  | (xs,expected) :: rest =>
    let (ys,bad) := run initial xs
    let (ok,i,j) := replay rest
    let (row,col) := match bad with
      | some n => (1,n)
      | none => (if i == 0 then 0 else i+1, j)
    (ys == expected && ok, row, col)

-- row 0 indicates no violation, otherwise 1-based test and prefix length.
def summary := replay trials
run_cmd do
  let nm := Lean.mkIdent `verified
  let predOk ← if summary.1 then `(term|true) else `(term|false)
  let row := Lean.Syntax.mkNumLit (toString summary.2.1)
  let col := Lean.Syntax.mkNumLit (toString summary.2.2)
  Lean.Elab.Command.elabCommand (← `(command| theorem $nm : summary = ($predOk,$row,$col) := by decide +kernel))
#check verified
#print axioms verified

end J50433027da4ae94fab55
namespace Jd602d1a5c322af40f1f9
structure State where
  r0 : List Int
def initial : State := ⟨([] : List Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if (decide (x > (0 : Int))) then (s.r0 ++ ([x] : List Int)) else (if (s.r0.contains (1 : Int)) then (s.r0.erase (1 : Int)) else s.r0.tail))⟩, (if (decide (x > (0 : Int))) then (0 : Int) else (if (s.r0.contains (1 : Int)) then (1 : Int) else (s.r0.headD 0))))
def invariant (s : State) : Bool := (decide (((Int.ofNat (s.r0.count (1 : Int))) + (Int.ofNat (s.r0.count (2 : Int)))) = (Int.ofNat s.r0.length)))
def trials : List (List Int × List Int) := [
([0], [0]),
([2, 0], [0, 2]),
([1, 2, 0, 0], [0, 0, 1, 2]),
([2, 1, 0, 0], [0, 0, 1, 2]),
([1, 2, 1, 0, 0, 0], [0, 0, 0, 1, 1, 2]),
([1, 1, 2, 2, 0, 0, 0, 0], [0, 0, 0, 0, 1, 1, 2, 2])]

def run (s : State) : List Int → List Int × Option Nat
  | [] => ([], if invariant s then none else some 0)
  | x :: xs =>
    let (next, y) := update s x
    let (ys, bad) := run next xs
    (y :: ys, if invariant s then bad.map Nat.succ else some 0)

def replay : List (List Int × List Int) → Bool × Nat × Nat
  | [] => (true, 0, 0)
  | (xs,expected) :: rest =>
    let (ys,bad) := run initial xs
    let (ok,i,j) := replay rest
    let (row,col) := match bad with
      | some n => (1,n)
      | none => (if i == 0 then 0 else i+1, j)
    (ys == expected && ok, row, col)

-- row 0 indicates no violation, otherwise 1-based test and prefix length.
def summary := replay trials
run_cmd do
  let nm := Lean.mkIdent `verified
  let predOk ← if summary.1 then `(term|true) else `(term|false)
  let row := Lean.Syntax.mkNumLit (toString summary.2.1)
  let col := Lean.Syntax.mkNumLit (toString summary.2.2)
  Lean.Elab.Command.elabCommand (← `(command| theorem $nm : summary = ($predOk,$row,$col) := by decide +kernel))
#check verified
#print axioms verified

end Jd602d1a5c322af40f1f9
namespace Jde873029b0c6019f9155
structure State where
  r0 : List Int
def initial : State := ⟨([] : List Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if (decide (x > (0 : Int))) then (s.r0 ++ ([x] : List Int)) else (s.r0.erase (s.r0.min?.getD 0)))⟩, (if (decide (x > (0 : Int))) then (0 : Int) else (s.r0.min?.getD 0)))
def invariant (s : State) : Bool := (decide (((Int.ofNat (s.r0.count (1 : Int))) + (Int.ofNat (s.r0.count (2 : Int)))) = (Int.ofNat s.r0.length)))
def trials : List (List Int × List Int) := [
([0], [0]),
([2, 0], [0, 2]),
([1, 2, 0, 0], [0, 0, 1, 2]),
([2, 1, 0, 0], [0, 0, 1, 2]),
([1, 2, 1, 0, 0, 0], [0, 0, 0, 1, 1, 2]),
([1, 1, 2, 2, 0, 0, 0, 0], [0, 0, 0, 0, 1, 1, 2, 2])]

def run (s : State) : List Int → List Int × Option Nat
  | [] => ([], if invariant s then none else some 0)
  | x :: xs =>
    let (next, y) := update s x
    let (ys, bad) := run next xs
    (y :: ys, if invariant s then bad.map Nat.succ else some 0)

def replay : List (List Int × List Int) → Bool × Nat × Nat
  | [] => (true, 0, 0)
  | (xs,expected) :: rest =>
    let (ys,bad) := run initial xs
    let (ok,i,j) := replay rest
    let (row,col) := match bad with
      | some n => (1,n)
      | none => (if i == 0 then 0 else i+1, j)
    (ys == expected && ok, row, col)

-- row 0 indicates no violation, otherwise 1-based test and prefix length.
def summary := replay trials
run_cmd do
  let nm := Lean.mkIdent `verified
  let predOk ← if summary.1 then `(term|true) else `(term|false)
  let row := Lean.Syntax.mkNumLit (toString summary.2.1)
  let col := Lean.Syntax.mkNumLit (toString summary.2.2)
  Lean.Elab.Command.elabCommand (← `(command| theorem $nm : summary = ($predOk,$row,$col) := by decide +kernel))
#check verified
#print axioms verified

end Jde873029b0c6019f9155
namespace Ja076cab72516db939a18
structure State where
  r0 : Int
  r1 : Int
def initial : State := ⟨(0 : Int),(0 : Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if (decide (x = (1 : Int))) then (1 : Int) else (if (decide (x = (3 : Int))) then (0 : Int) else s.r0)),(if (decide (x = (4 : Int))) then (0 : Int) else (if ((decide (x = (2 : Int))) && (decide (s.r0 = (1 : Int)))) then (1 : Int) else s.r1))⟩, (if (decide (x = (4 : Int))) then (0 : Int) else (if ((decide (x = (2 : Int))) && (decide (s.r0 = (1 : Int)))) then (1 : Int) else s.r1)))
def invariant (s : State) : Bool := (((decide (s.r0 = (0 : Int))) || (decide (s.r0 = (1 : Int)))) && ((decide (s.r1 = (0 : Int))) || (decide (s.r1 = (1 : Int)))))
def trials : List (List Int × List Int) := [
([0], [0]),
([2, 0], [0, 0]),
([1, 2, 0, 4], [0, 1, 1, 0]),
([2, 1, 0], [0, 0, 0]),
([1, 2, 3, 1, 0], [0, 1, 1, 1, 1]),
([1, 2, 3, 4, 2, 0], [0, 1, 1, 0, 0, 0])]

def run (s : State) : List Int → List Int × Option Nat
  | [] => ([], if invariant s then none else some 0)
  | x :: xs =>
    let (next, y) := update s x
    let (ys, bad) := run next xs
    (y :: ys, if invariant s then bad.map Nat.succ else some 0)

def replay : List (List Int × List Int) → Bool × Nat × Nat
  | [] => (true, 0, 0)
  | (xs,expected) :: rest =>
    let (ys,bad) := run initial xs
    let (ok,i,j) := replay rest
    let (row,col) := match bad with
      | some n => (1,n)
      | none => (if i == 0 then 0 else i+1, j)
    (ys == expected && ok, row, col)

-- row 0 indicates no violation, otherwise 1-based test and prefix length.
def summary := replay trials
run_cmd do
  let nm := Lean.mkIdent `verified
  let predOk ← if summary.1 then `(term|true) else `(term|false)
  let row := Lean.Syntax.mkNumLit (toString summary.2.1)
  let col := Lean.Syntax.mkNumLit (toString summary.2.2)
  Lean.Elab.Command.elabCommand (← `(command| theorem $nm : summary = ($predOk,$row,$col) := by decide +kernel))
#check verified
#print axioms verified

end Ja076cab72516db939a18
namespace Je4b2ffadc594009c11b4
structure State where
  r0 : Int
  r1 : Int
def initial : State := ⟨(0 : Int),(0 : Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if (decide (x = (1 : Int))) then (1 : Int) else (if (decide (x = (3 : Int))) then (0 : Int) else s.r0)),(if (decide (x = (4 : Int))) then (0 : Int) else (if ((decide (x = (2 : Int))) && (decide (s.r0 = (1 : Int)))) then (1 : Int) else s.r1))⟩, (if ((decide (s.r0 = (1 : Int))) && ((decide (s.r1 = (1 : Int))) || (decide (x = (2 : Int))))) then (1 : Int) else (0 : Int)))
def invariant (s : State) : Bool := ((decide (s.r0 ≥ (0 : Int))) && (decide (s.r0 ≤ (1 : Int))) && (decide (s.r1 ≥ (0 : Int))) && (decide (s.r1 ≤ (1 : Int))))
def trials : List (List Int × List Int) := [
([0], [0]),
([2, 0], [0, 0]),
([1, 2, 0, 4], [0, 1, 1, 1]),
([2, 1, 0], [0, 0, 0]),
([1, 2, 3, 1, 0], [0, 1, 1, 0, 1]),
([1, 2, 3, 4, 2, 0], [0, 1, 1, 0, 0, 0])]

def run (s : State) : List Int → List Int × Option Nat
  | [] => ([], if invariant s then none else some 0)
  | x :: xs =>
    let (next, y) := update s x
    let (ys, bad) := run next xs
    (y :: ys, if invariant s then bad.map Nat.succ else some 0)

def replay : List (List Int × List Int) → Bool × Nat × Nat
  | [] => (true, 0, 0)
  | (xs,expected) :: rest =>
    let (ys,bad) := run initial xs
    let (ok,i,j) := replay rest
    let (row,col) := match bad with
      | some n => (1,n)
      | none => (if i == 0 then 0 else i+1, j)
    (ys == expected && ok, row, col)

-- row 0 indicates no violation, otherwise 1-based test and prefix length.
def summary := replay trials
run_cmd do
  let nm := Lean.mkIdent `verified
  let predOk ← if summary.1 then `(term|true) else `(term|false)
  let row := Lean.Syntax.mkNumLit (toString summary.2.1)
  let col := Lean.Syntax.mkNumLit (toString summary.2.2)
  Lean.Elab.Command.elabCommand (← `(command| theorem $nm : summary = ($predOk,$row,$col) := by decide +kernel))
#check verified
#print axioms verified

end Je4b2ffadc594009c11b4
namespace Jefb7537350f3accca161
structure State where
  r0 : Int
  r1 : Int
def initial : State := ⟨(0 : Int),(0 : Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if (decide (x = (1 : Int))) then (1 : Int) else (if (decide (x = (3 : Int))) then (0 : Int) else s.r0)),(if ((decide (x = (3 : Int))) || (decide (x = (4 : Int)))) then (0 : Int) else (if ((decide (x = (2 : Int))) && (decide (s.r0 = (1 : Int)))) then (1 : Int) else s.r1))⟩, (if ((decide (x = (3 : Int))) || (decide (x = (4 : Int)))) then (0 : Int) else (if ((decide (x = (2 : Int))) && (decide (s.r0 = (1 : Int)))) then (1 : Int) else s.r1)))
def invariant (s : State) : Bool := (decide (s.r0 ≥ s.r1))
def trials : List (List Int × List Int) := [
([0], [0]),
([2, 0], [0, 0]),
([1, 2, 0, 4], [0, 1, 1, 0]),
([2, 1, 0], [0, 0, 0]),
([1, 2, 3, 1, 0], [0, 1, 0, 0, 0]),
([1, 2, 3, 4, 2, 0], [0, 1, 0, 0, 0, 0])]

def run (s : State) : List Int → List Int × Option Nat
  | [] => ([], if invariant s then none else some 0)
  | x :: xs =>
    let (next, y) := update s x
    let (ys, bad) := run next xs
    (y :: ys, if invariant s then bad.map Nat.succ else some 0)

def replay : List (List Int × List Int) → Bool × Nat × Nat
  | [] => (true, 0, 0)
  | (xs,expected) :: rest =>
    let (ys,bad) := run initial xs
    let (ok,i,j) := replay rest
    let (row,col) := match bad with
      | some n => (1,n)
      | none => (if i == 0 then 0 else i+1, j)
    (ys == expected && ok, row, col)

-- row 0 indicates no violation, otherwise 1-based test and prefix length.
def summary := replay trials
run_cmd do
  let nm := Lean.mkIdent `verified
  let predOk ← if summary.1 then `(term|true) else `(term|false)
  let row := Lean.Syntax.mkNumLit (toString summary.2.1)
  let col := Lean.Syntax.mkNumLit (toString summary.2.2)
  Lean.Elab.Command.elabCommand (← `(command| theorem $nm : summary = ($predOk,$row,$col) := by decide +kernel))
#check verified
#print axioms verified

end Jefb7537350f3accca161
namespace Jad307746932fd4e68144
structure State where
  r0 : Int
  r1 : Int
  r2 : Int
def initial : State := ⟨(0 : Int),(1 : Int),(0 : Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if (decide (x = (1 : Int))) then (s.r0 + (1 : Int)) else (if (decide (x = (2 : Int))) then (s.r0 - (1 : Int)) else s.r0)),(if (decide (x = (3 : Int))) then (1 : Int) else (0 : Int)),(if (decide (x = (3 : Int))) then s.r0 else s.r2)⟩, (if (decide (x = (3 : Int))) then s.r0 else s.r2))
def invariant (s : State) : Bool := ((decide (s.r2 = (0 : Int))) || (decide (s.r1 = (1 : Int))))
def trials : List (List Int × List Int) := [
([0, 3, 0], [0, 0, 0]),
([1, 3], [0, 1]),
([2, 3], [0, -1]),
([1, 3, 1], [0, 1, 1]),
([2, 3, 2], [0, -1, -1]),
([1, 1, 3], [0, 0, 2])]

def run (s : State) : List Int → List Int × Option Nat
  | [] => ([], if invariant s then none else some 0)
  | x :: xs =>
    let (next, y) := update s x
    let (ys, bad) := run next xs
    (y :: ys, if invariant s then bad.map Nat.succ else some 0)

def replay : List (List Int × List Int) → Bool × Nat × Nat
  | [] => (true, 0, 0)
  | (xs,expected) :: rest =>
    let (ys,bad) := run initial xs
    let (ok,i,j) := replay rest
    let (row,col) := match bad with
      | some n => (1,n)
      | none => (if i == 0 then 0 else i+1, j)
    (ys == expected && ok, row, col)

-- row 0 indicates no violation, otherwise 1-based test and prefix length.
def summary := replay trials
run_cmd do
  let nm := Lean.mkIdent `verified
  let predOk ← if summary.1 then `(term|true) else `(term|false)
  let row := Lean.Syntax.mkNumLit (toString summary.2.1)
  let col := Lean.Syntax.mkNumLit (toString summary.2.2)
  Lean.Elab.Command.elabCommand (← `(command| theorem $nm : summary = ($predOk,$row,$col) := by decide +kernel))
#check verified
#print axioms verified

end Jad307746932fd4e68144
namespace Jc92dda88fe11e26736fd
structure State where
  r0 : Int
  r1 : Int
  r2 : Int
def initial : State := ⟨(0 : Int),(1 : Int),(0 : Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if (decide (x = (1 : Int))) then (s.r0 + (1 : Int)) else (if (decide (x = (2 : Int))) then (s.r0 - (1 : Int)) else s.r0)),(if (decide (x = (3 : Int))) then (1 : Int) else (0 : Int)),(if (decide (x = (3 : Int))) then s.r0 else s.r2)⟩, (if (decide (x = (3 : Int))) then s.r0 else s.r2))
def invariant (s : State) : Bool := ((decide (s.r1 = (0 : Int))) || (decide (s.r0 = s.r2)))
def trials : List (List Int × List Int) := [
([0, 3, 0], [0, 0, 0]),
([1, 3], [0, 1]),
([2, 3], [0, -1]),
([1, 3, 1], [0, 1, 1]),
([2, 3, 2], [0, -1, -1]),
([1, 1, 3], [0, 0, 2])]

def run (s : State) : List Int → List Int × Option Nat
  | [] => ([], if invariant s then none else some 0)
  | x :: xs =>
    let (next, y) := update s x
    let (ys, bad) := run next xs
    (y :: ys, if invariant s then bad.map Nat.succ else some 0)

def replay : List (List Int × List Int) → Bool × Nat × Nat
  | [] => (true, 0, 0)
  | (xs,expected) :: rest =>
    let (ys,bad) := run initial xs
    let (ok,i,j) := replay rest
    let (row,col) := match bad with
      | some n => (1,n)
      | none => (if i == 0 then 0 else i+1, j)
    (ys == expected && ok, row, col)

-- row 0 indicates no violation, otherwise 1-based test and prefix length.
def summary := replay trials
run_cmd do
  let nm := Lean.mkIdent `verified
  let predOk ← if summary.1 then `(term|true) else `(term|false)
  let row := Lean.Syntax.mkNumLit (toString summary.2.1)
  let col := Lean.Syntax.mkNumLit (toString summary.2.2)
  Lean.Elab.Command.elabCommand (← `(command| theorem $nm : summary = ($predOk,$row,$col) := by decide +kernel))
#check verified
#print axioms verified

end Jc92dda88fe11e26736fd
