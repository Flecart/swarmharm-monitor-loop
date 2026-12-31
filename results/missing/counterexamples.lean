import Lean
set_option autoImplicit false
set_option maxRecDepth 8192
set_option maxHeartbeats 4000000
set_option format.width 220
set_option linter.unusedVariables false
namespace J362dae1c8e76e7c4d451
structure State where
  r0 : Int
  r1 : Int
  r2 : Int
  r3 : List Int
def initial : State := ⟨(0 : Int),(0 : Int),(3 : Int),([] : List Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨s.r1,(if (decide (x = (3 : Int))) then (s.r3.headD 0) else (0 : Int)),(if (decide (x = (1 : Int))) then ((s.r2 + s.r0) + (1 : Int)) else (if ((decide (x = (0 : Int))) || (decide (x = (2 : Int)))) then (max (0 : Int) ((s.r2 + s.r0) - (1 : Int))) else (s.r2 + s.r0))),(if (decide (x = (2 : Int))) then (s.r3 ++ ([(if (decide ((s.r2 + s.r0) > (0 : Int))) then (1 : Int) else (0 : Int))] : List Int)) else (if (decide (x = (3 : Int))) then s.r3.tail else s.r3))⟩, (if (decide (x = (1 : Int))) then ((s.r2 + s.r0) + (1 : Int)) else (if ((decide (x = (0 : Int))) || (decide (x = (2 : Int)))) then (max (0 : Int) ((s.r2 + s.r0) - (1 : Int))) else (s.r2 + s.r0))))
def invariant (s : State) : Bool := ((decide (s.r2 ≥ (0 : Int))) && (decide (s.r0 ≥ (0 : Int))) && (decide (s.r0 ≤ (1 : Int))) && (decide (s.r1 ≥ (0 : Int))) && (decide (s.r1 ≤ (1 : Int))) && (decide (((Int.ofNat (s.r3.count (0 : Int))) + (Int.ofNat (s.r3.count (1 : Int)))) = (Int.ofNat s.r3.length))))
def trials : List (List Int × List Int) := [
([0, 0, 2, 4, 0, 0, 2, 3, 2, 4, 2, 1, 3, 3, 0], [2, 1, 0, 0, 0, 0, 0, 0, 0, 1, 0, 1, 1, 1, 1])]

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

end J362dae1c8e76e7c4d451
namespace Jd606cdefaf2bb55ef47b
structure State where
  r0 : Int
  r1 : Int
def initial : State := ⟨(0 : Int),(3 : Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if ((decide (x = (2 : Int))) && (decide (s.r1 > (0 : Int)))) then (s.r0 + (1 : Int)) else (if (decide (x = (3 : Int))) then (max (0 : Int) (s.r0 - (2 : Int))) else s.r0)),(if (decide (x = (1 : Int))) then (s.r1 + (1 : Int)) else (if ((decide (x = (0 : Int))) || (decide (x = (2 : Int)))) then (max (0 : Int) (s.r1 - (1 : Int))) else (if (decide (x = (3 : Int))) then (s.r1 + (min (2 : Int) s.r0)) else s.r1)))⟩, (if (decide (x = (1 : Int))) then (s.r1 + (1 : Int)) else (if ((decide (x = (0 : Int))) || (decide (x = (2 : Int)))) then (max (0 : Int) (s.r1 - (1 : Int))) else (if (decide (x = (3 : Int))) then (s.r1 + (min (2 : Int) s.r0)) else s.r1))))
def invariant (s : State) : Bool := ((decide (s.r1 ≥ (0 : Int))) && (decide (s.r0 ≥ (0 : Int))))
def trials : List (List Int × List Int) := [
([2, 2, 3], [2, 1, 2])]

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

end Jd606cdefaf2bb55ef47b
namespace J848bc757f042a1f3c685
structure State where
  r0 : Int
  r1 : Int
def initial : State := ⟨(0 : Int),(0 : Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if (decide (x = (1 : Int))) then (1 : Int) else (if (decide (x = (3 : Int))) then (0 : Int) else s.r0)),(if ((decide (x = (3 : Int))) || (decide (x = (4 : Int)))) then (0 : Int) else (if ((decide (x = (2 : Int))) && (decide (s.r0 = (1 : Int)))) then (1 : Int) else s.r1))⟩, (if ((decide (x = (3 : Int))) || (decide (x = (4 : Int)))) then (0 : Int) else (if ((decide (x = (2 : Int))) && (decide (s.r0 = (1 : Int)))) then (1 : Int) else s.r1)))
def invariant (s : State) : Bool := ((decide ((0 : Int) ≤ s.r1)) && (decide (s.r1 ≤ s.r0)) && (decide (s.r0 ≤ (1 : Int))))
def trials : List (List Int × List Int) := [
([1, 2, 1, 1, 1], [0, 1, 1, 1, 0])]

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

end J848bc757f042a1f3c685
namespace J2b4769d6b75504efb959
structure State where
  r0 : Int
  r1 : List Int
def initial : State := ⟨(0 : Int),([] : List Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if (decide (x > (0 : Int))) then s.r0 else ((s.r0 + (1 : Int)) % (3 : Int))),(if (decide (x > (0 : Int))) then (s.r1 ++ ([x] : List Int)) else (if (decide (s.r0 = (2 : Int))) then s.r1.tail else (s.r1.erase (s.r1.min?.getD 0))))⟩, (if (decide (x > (0 : Int))) then (0 : Int) else (if (decide (s.r0 = (2 : Int))) then (s.r1.headD 0) else (s.r1.min?.getD 0))))
def invariant (s : State) : Bool := ((decide (s.r0 ≥ (0 : Int))) && (decide (s.r0 < (3 : Int))))
def trials : List (List Int × List Int) := [
([0, 0, 2, 1, 0], [0, 0, 0, 0, 1])]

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

end J2b4769d6b75504efb959
namespace J92b42a2a10fa87a54731
structure State where
  r0 : Int
  r1 : List Int
def initial : State := ⟨(3 : Int),([] : List Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if ((decide (x = (1 : Int))) || ((decide (x = (3 : Int))) && (decide ((s.r1.headD 0) = (1 : Int))))) then (s.r0 + (1 : Int)) else (if ((decide (s.r0 > (0 : Int))) && ((decide (x = (2 : Int))) || ((decide (x = (0 : Int))) && (!(s.r1.contains (0 : Int)))))) then (s.r0 - (1 : Int)) else s.r0)),(if (decide (x = (2 : Int))) then ((if (decide (s.r0 > (0 : Int))) then ([(1 : Int)] : List Int) else ([(0 : Int)] : List Int)) ++ s.r1) else (if ((decide (x = (0 : Int))) && (decide (s.r0 = (0 : Int)))) then (([(0 : Int)] : List Int) ++ s.r1) else (if (decide (x = (0 : Int))) then (s.r1.erase (0 : Int)) else (if (decide (x = (3 : Int))) then s.r1.tail else s.r1))))⟩, (if ((decide (x = (1 : Int))) || ((decide (x = (3 : Int))) && (decide ((s.r1.headD 0) = (1 : Int))))) then (s.r0 + (1 : Int)) else (if ((decide (s.r0 > (0 : Int))) && ((decide (x = (2 : Int))) || ((decide (x = (0 : Int))) && (!(s.r1.contains (0 : Int)))))) then (s.r0 - (1 : Int)) else s.r0)))
def invariant (s : State) : Bool := ((decide (s.r0 ≥ (0 : Int))) && (decide (((Int.ofNat (s.r1.count (0 : Int))) + (Int.ofNat (s.r1.count (1 : Int)))) = (Int.ofNat s.r1.length))))
def trials : List (List Int × List Int) := [
([2, 3], [2, 2])]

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

end J92b42a2a10fa87a54731
namespace J5d2e43b1f457037523c9
structure State where
  r0 : Int
  r1 : Int
def initial : State := ⟨(0 : Int),(3 : Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if ((decide (x = (2 : Int))) && (decide (s.r1 > (0 : Int)))) then (s.r0 + (1 : Int)) else (if ((decide (x = (0 : Int))) && (decide (s.r1 = (0 : Int)))) then (max (0 : Int) (s.r0 - (1 : Int))) else (if (decide (x = (3 : Int))) then (max (0 : Int) (s.r0 - (2 : Int))) else s.r0))),(if (decide (x = (1 : Int))) then (s.r1 + (1 : Int)) else (if ((decide (x = (0 : Int))) || (decide (x = (2 : Int)))) then (max (0 : Int) (s.r1 - (1 : Int))) else (if (decide (x = (3 : Int))) then (s.r1 + (min (2 : Int) s.r0)) else s.r1)))⟩, (if (decide (x = (1 : Int))) then (s.r1 + (1 : Int)) else (if ((decide (x = (0 : Int))) || (decide (x = (2 : Int)))) then (max (0 : Int) (s.r1 - (1 : Int))) else (if (decide (x = (3 : Int))) then (s.r1 + (min (2 : Int) s.r0)) else s.r1))))
def invariant (s : State) : Bool := ((decide (s.r1 ≥ (0 : Int))) && (decide (s.r0 ≥ (0 : Int))))
def trials : List (List Int × List Int) := [
([2, 2, 3], [2, 1, 2])]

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

end J5d2e43b1f457037523c9
namespace Jb387b9ad37cd880767cf
structure State where
  r0 : Int
  r1 : List Int
def initial : State := ⟨(1 : Int),([] : List Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if ((decide (x = (0 : Int))) && (decide ((Int.ofNat s.r1.length) > (0 : Int)))) then ((3 : Int) - s.r0) else s.r0),(if (decide (x > (0 : Int))) then (s.r1 ++ ([x] : List Int)) else (if (s.r1.contains s.r0) then (s.r1.erase s.r0) else s.r1.tail))⟩, (if (decide (x > (0 : Int))) then (0 : Int) else (if (s.r1.contains s.r0) then s.r0 else (s.r1.headD 0))))
def invariant (s : State) : Bool := (((decide (s.r0 = (1 : Int))) || (decide (s.r0 = (2 : Int)))) && (decide (((Int.ofNat (s.r1.count (1 : Int))) + (Int.ofNat (s.r1.count (2 : Int)))) = (Int.ofNat s.r1.length))))
def trials : List (List Int × List Int) := [
([2, 2, 0, 1, 0], [0, 0, 2, 0, 1])]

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

end Jb387b9ad37cd880767cf
namespace Je2d44da65fb3c2fde83f
structure State where
  r0 : Int
  r1 : Int
def initial : State := ⟨(0 : Int),(0 : Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if (decide (x = (1 : Int))) then (1 : Int) else (if (decide (x = (3 : Int))) then (0 : Int) else s.r0)),(if ((decide (x = (1 : Int))) || (decide (x = (3 : Int))) || (decide (x = (4 : Int)))) then (0 : Int) else (if ((decide (x = (2 : Int))) && (decide (s.r0 = (1 : Int)))) then (1 : Int) else s.r1))⟩, (if ((decide (x = (3 : Int))) || (decide (x = (4 : Int)))) then (0 : Int) else (if ((decide (x = (2 : Int))) && (decide (s.r0 = (1 : Int)))) then (1 : Int) else s.r1)))
def invariant (s : State) : Bool := (decide (s.r0 ≥ s.r1))
def trials : List (List Int × List Int) := [
([1, 2, 1, 1], [0, 1, 1, 1])]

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

end Je2d44da65fb3c2fde83f
namespace J005357c5edc5f2cc8205
structure State where
  r0 : Int
  r1 : Int
  r2 : Int
def initial : State := ⟨(0 : Int),(1 : Int),(0 : Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if (decide (x = (1 : Int))) then (s.r0 + (1 : Int)) else (if (decide (x = (2 : Int))) then (s.r0 - (1 : Int)) else s.r0)),(if ((decide (x = (3 : Int))) || ((decide (x = (1 : Int))) && (decide ((s.r0 - s.r2) ≥ (2 : Int)))) || ((decide (x = (2 : Int))) && (decide ((s.r0 - s.r2) ≤ (-(2 : Int)))))) then (1 : Int) else (0 : Int)),(if (decide (x = (3 : Int))) then s.r0 else (if ((decide (x = (1 : Int))) && (decide ((s.r0 - s.r2) ≥ (2 : Int)))) then (s.r0 + (1 : Int)) else (if ((decide (x = (2 : Int))) && (decide ((s.r0 - s.r2) ≤ (-(2 : Int))))) then (s.r0 - (1 : Int)) else s.r2)))⟩, (if (decide (x = (3 : Int))) then s.r0 else (if ((decide (x = (1 : Int))) && (decide ((s.r0 - s.r2) ≥ (2 : Int)))) then (s.r0 + (1 : Int)) else (if ((decide (x = (2 : Int))) && (decide ((s.r0 - s.r2) ≤ (-(2 : Int))))) then (s.r0 - (1 : Int)) else s.r2))))
def invariant (s : State) : Bool := ((decide ((s.r0 - s.r2) ≥ (-(2 : Int)))) && (decide ((s.r0 - s.r2) ≤ (2 : Int))) && ((decide (s.r1 = (0 : Int))) || (decide (s.r0 = s.r2))))
def trials : List (List Int × List Int) := [
([1, 1, 2], [0, 0, 1])]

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

end J005357c5edc5f2cc8205
namespace Jcb31259a19c8bc9bf0a6
structure State where
  r0 : List Int
def initial : State := ⟨([] : List Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if (decide (x > (0 : Int))) then (s.r0 ++ ([x] : List Int)) else s.r0.tail)⟩, (if (decide (x > (0 : Int))) then (0 : Int) else (s.r0.headD 0)))
def invariant (s : State) : Bool := (!(s.r0.contains (0 : Int)))
def trials : List (List Int × List Int) := [
([2, 1, 0], [0, 0, 1])]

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

end Jcb31259a19c8bc9bf0a6
namespace J9fb5927e9b2862661796
structure State where
  r0 : List Int
def initial : State := ⟨([] : List Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if ((decide (x > (0 : Int))) && (decide ((Int.ofNat s.r0.length) < (2 : Int)))) then (s.r0 ++ ([x] : List Int)) else (if (decide (x > (0 : Int))) then (s.r0.tail ++ ([x] : List Int)) else s.r0.tail))⟩, (if (decide (x > (0 : Int))) then (0 : Int) else (s.r0.headD 0)))
def invariant (s : State) : Bool := (decide ((Int.ofNat s.r0.length) ≤ (2 : Int)))
def trials : List (List Int × List Int) := [
([1, 2, 1, 0], [0, 0, 0, 1])]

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

end J9fb5927e9b2862661796
namespace Jec75841ace9c506eeaca
structure State where
  r0 : Int
  r1 : Int
def initial : State := ⟨(3 : Int),(0 : Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if (decide (x = (1 : Int))) then (s.r0 + (1 : Int)) else (if (decide (x = (0 : Int))) then (max (0 : Int) (s.r0 - (1 : Int))) else (if ((decide (x = (3 : Int))) && (decide (s.r1 > (0 : Int)))) then (s.r0 + (1 : Int)) else s.r0))),(if ((decide (x = (2 : Int))) && (decide (s.r0 > (0 : Int)))) then (s.r1 + (1 : Int)) else (if ((decide (x = (3 : Int))) && (decide (s.r1 > (0 : Int)))) then (s.r1 - (1 : Int)) else s.r1))⟩, (if (decide (x = (1 : Int))) then (s.r0 + (1 : Int)) else (if (decide (x = (0 : Int))) then (max (0 : Int) (s.r0 - (1 : Int))) else (if ((decide (x = (3 : Int))) && (decide (s.r1 > (0 : Int)))) then (s.r0 + (1 : Int)) else s.r0))))
def invariant (s : State) : Bool := ((decide (s.r0 ≥ (0 : Int))) && (decide (s.r1 ≥ (0 : Int))))
def trials : List (List Int × List Int) := [
([2], [2])]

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

end Jec75841ace9c506eeaca
namespace Jc55e478c4a69f788928e
structure State where
  r0 : Int
def initial : State := ⟨(3 : Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if (decide (x = (1 : Int))) then (s.r0 + (1 : Int)) else (if ((decide (x = (0 : Int))) || (decide (x = (2 : Int)))) then (max (0 : Int) (s.r0 - (1 : Int))) else s.r0))⟩, (if (decide (x = (1 : Int))) then (s.r0 + (1 : Int)) else (if ((decide (x = (0 : Int))) || (decide (x = (2 : Int)))) then (max (0 : Int) (s.r0 - (1 : Int))) else s.r0)))
def invariant (s : State) : Bool := (decide (s.r0 ≥ (0 : Int)))
def trials : List (List Int × List Int) := [
([2, 3, 1, 1], [2, 2, 3, 5])]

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

end Jc55e478c4a69f788928e
namespace J91a55fe9ae81426b7d63
structure State where
  r0 : List Int
def initial : State := ⟨([] : List Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨((s.r0.erase x) ++ ([x] : List Int))⟩, (if (s.r0.contains x) then (1 : Int) else (0 : Int)))
def invariant (s : State) : Bool := (decide ((Int.ofNat s.r0.length) ≤ (4 : Int)))
def trials : List (List Int × List Int) := [
([1, 2, 3, 2], [0, 0, 0, 0])]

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

end J91a55fe9ae81426b7d63
namespace J1ca469a4c69b1a4c0c0c
structure State where
  r0 : List Int
def initial : State := ⟨([] : List Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if (decide (x > (0 : Int))) then (s.r0 ++ ([x] : List Int)) else (if (s.r0.contains (1 : Int)) then (s.r0.erase (1 : Int)) else s.r0.tail))⟩, (if (decide (x > (0 : Int))) then (0 : Int) else (if (s.r0.contains (1 : Int)) then (1 : Int) else (s.r0.headD 0))))
def invariant (s : State) : Bool := (decide (((Int.ofNat (s.r0.count (1 : Int))) + (Int.ofNat (s.r0.count (2 : Int)))) = (Int.ofNat s.r0.length)))
def trials : List (List Int × List Int) := [
([2, 1, 2, 0, 1, 0, 1, 0], [0, 0, 0, 1, 0, 1, 0, 2])]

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

end J1ca469a4c69b1a4c0c0c
namespace J5a3a0ce7a32e695a7002
structure State where
  r0 : List Int
def initial : State := ⟨([] : List Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if (decide (x > (0 : Int))) then (s.r0 ++ ([x] : List Int)) else (s.r0.erase (s.r0.min?.getD 0)))⟩, (if (decide (x > (0 : Int))) then (0 : Int) else (s.r0.min?.getD 0)))
def invariant (s : State) : Bool := (decide (((Int.ofNat (s.r0.count (1 : Int))) + (Int.ofNat (s.r0.count (2 : Int)))) = (Int.ofNat s.r0.length)))
def trials : List (List Int × List Int) := [
([1, 1, 2, 0, 0], [0, 0, 0, 1, 2])]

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

end J5a3a0ce7a32e695a7002
namespace Jf823d6aa9b2d42e78de5
structure State where
  r0 : Int
  r1 : Int
def initial : State := ⟨(0 : Int),(0 : Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if (decide (x = (1 : Int))) then (1 : Int) else (if (decide (x = (3 : Int))) then (0 : Int) else s.r0)),(if (decide (x = (4 : Int))) then (0 : Int) else (if ((decide (x = (2 : Int))) && (decide (s.r0 = (1 : Int)))) then (1 : Int) else s.r1))⟩, (if ((decide (s.r0 = (1 : Int))) && ((decide (s.r1 = (1 : Int))) || (decide (x = (2 : Int))))) then (1 : Int) else (0 : Int)))
def invariant (s : State) : Bool := ((decide (s.r0 ≥ (0 : Int))) && (decide (s.r0 ≤ (1 : Int))) && (decide (s.r1 ≥ (0 : Int))) && (decide (s.r1 ≤ (1 : Int))))
def trials : List (List Int × List Int) := [
([1, 2, 3], [0, 1, 0])]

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

end Jf823d6aa9b2d42e78de5
namespace J937456ed8ea9086fce7e
structure State where
  r0 : Int
  r1 : Int
def initial : State := ⟨(0 : Int),(0 : Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if (decide (x = (1 : Int))) then (1 : Int) else (if (decide (x = (3 : Int))) then (0 : Int) else s.r0)),(if ((decide (x = (3 : Int))) || (decide (x = (4 : Int)))) then (0 : Int) else (if ((decide (x = (2 : Int))) && (decide (s.r0 = (1 : Int)))) then (1 : Int) else s.r1))⟩, (if ((decide (x = (3 : Int))) || (decide (x = (4 : Int)))) then (0 : Int) else (if ((decide (x = (2 : Int))) && (decide (s.r0 = (1 : Int)))) then (1 : Int) else s.r1)))
def invariant (s : State) : Bool := (decide (s.r0 ≥ s.r1))
def trials : List (List Int × List Int) := [
([1, 2, 1, 1, 1], [0, 1, 1, 1, 0])]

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

end J937456ed8ea9086fce7e
namespace J30dd3f14f5a6fdf590fd
structure State where
  r0 : Int
  r1 : Int
  r2 : Int
def initial : State := ⟨(0 : Int),(1 : Int),(0 : Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if (decide (x = (1 : Int))) then (s.r0 + (1 : Int)) else (if (decide (x = (2 : Int))) then (s.r0 - (1 : Int)) else s.r0)),(if (decide (x = (3 : Int))) then (1 : Int) else (0 : Int)),(if (decide (x = (3 : Int))) then s.r0 else s.r2)⟩, (if (decide (x = (3 : Int))) then s.r0 else s.r2))
def invariant (s : State) : Bool := ((decide (s.r2 = (0 : Int))) || (decide (s.r1 = (1 : Int))))
def trials : List (List Int × List Int) := [
([1, 1, 1], [0, 0, 3])]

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

end J30dd3f14f5a6fdf590fd
namespace J9336aa64d6e0ef560181
structure State where
  r0 : Int
  r1 : Int
  r2 : Int
def initial : State := ⟨(0 : Int),(1 : Int),(0 : Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if (decide (x = (1 : Int))) then (s.r0 + (1 : Int)) else (if (decide (x = (2 : Int))) then (s.r0 - (1 : Int)) else s.r0)),(if (decide (x = (3 : Int))) then (1 : Int) else (0 : Int)),(if (decide (x = (3 : Int))) then s.r0 else s.r2)⟩, (if (decide (x = (3 : Int))) then s.r0 else s.r2))
def invariant (s : State) : Bool := ((decide (s.r1 = (0 : Int))) || (decide (s.r0 = s.r2)))
def trials : List (List Int × List Int) := [
([1, 1], [0, 2])]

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

end J9336aa64d6e0ef560181
namespace Jb8d8bd78aced5997b132
structure State where
  r0 : Int
  r1 : Int
  r2 : Int
def initial : State := ⟨(0 : Int),(1 : Int),(0 : Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if (decide (x = (1 : Int))) then (s.r0 + (1 : Int)) else (if (decide (x = (2 : Int))) then (s.r0 - (1 : Int)) else s.r0)),(if (decide (x = (3 : Int))) then (1 : Int) else (0 : Int)),(if (decide (x = (3 : Int))) then s.r0 else s.r2)⟩, (if (decide (x = (3 : Int))) then s.r0 else s.r2))
def invariant (s : State) : Bool := ((decide (s.r1 = (0 : Int))) || (decide (s.r0 = s.r2)))
def trials : List (List Int × List Int) := [
([1, 1, 1], [0, 0, 1])]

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

end Jb8d8bd78aced5997b132
