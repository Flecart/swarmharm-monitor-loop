import Lean
set_option autoImplicit false
set_option maxRecDepth 8192
set_option maxHeartbeats 4000000
set_option format.width 220
set_option linter.unusedVariables false
namespace J779ae5e036000bb63702
structure State where
  r0 : List Int
def initial : State := ⟨([] : List Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if (decide (x > (0 : Int))) then (s.r0 ++ ([x] : List Int)) else (s.r0.erase (s.r0.min?.getD 0)))⟩, (if (decide (x > (0 : Int))) then (0 : Int) else (s.r0.min?.getD 0)))
def invariant (s : State) : Bool := (decide ((Int.ofNat s.r0.length) = (((Int.ofNat (s.r0.count (1 : Int))) + (Int.ofNat (s.r0.count (2 : Int)))) + (Int.ofNat (s.r0.count (3 : Int))))))
def trials : List (List Int × List Int) := [
([0], [0]),
([1, 0], [0, 1]),
([1, 2, 3, 0, 0, 0], [0, 0, 0, 1, 2, 3]),
([3, 2, 1, 3, 1, 2, 0, 0, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0, 1, 1, 2, 2, 3, 3]),
([1, 2, 0, 3, 2, 0, 1, 0, 0, 0], [0, 0, 1, 0, 0, 2, 0, 1, 2, 3]),
([0, 0, 3, 3, 3, 1, 0, 1, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0, 1, 0, 1, 3, 3, 3]),
([3, 2, 0, 1, 0, 0, 0], [0, 0, 2, 0, 1, 3, 0])]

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

end J779ae5e036000bb63702
namespace J18f4aa3be72d82a4bb4a
structure State where
  r0 : List Int
def initial : State := ⟨([] : List Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if (decide (x > (0 : Int))) then (s.r0 ++ ([x] : List Int)) else (s.r0.erase (s.r0.min?.getD 0)))⟩, (if (decide (x > (0 : Int))) then (0 : Int) else (s.r0.min?.getD 0)))
def invariant (s : State) : Bool := (decide ((Int.ofNat s.r0.length) = (((Int.ofNat (s.r0.count (1 : Int))) + (Int.ofNat (s.r0.count (2 : Int)))) + (Int.ofNat (s.r0.count (3 : Int))))))
def trials : List (List Int × List Int) := [
([0], [0]),
([1, 0], [0, 1]),
([1, 2, 3, 0, 0, 0], [0, 0, 0, 1, 2, 3]),
([3, 2, 1, 3, 1, 2, 0, 0, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0, 1, 1, 2, 2, 3, 3]),
([1, 2, 0, 3, 2, 0, 1, 0, 0, 0], [0, 0, 1, 0, 0, 2, 0, 1, 2, 3]),
([0, 0, 3, 3, 3, 1, 0, 1, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0, 1, 0, 1, 3, 3, 3]),
([3, 2, 0, 3, 0, 2, 0], [0, 0, 2, 0, 3, 0, 2])]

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

end J18f4aa3be72d82a4bb4a
namespace Jd5b5f56b31d42a94f50a
structure State where
  r0 : List Int
def initial : State := ⟨([] : List Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if (decide (x = (0 : Int))) then s.r0.tail else (if (decide ((Int.ofNat s.r0.length) ≥ (3 : Int))) then (s.r0.tail ++ ([x] : List Int)) else (s.r0 ++ ([x] : List Int))))⟩, (if (decide (x = (0 : Int))) then (s.r0.headD 0) else (0 : Int)))
def invariant (s : State) : Bool := (decide ((Int.ofNat s.r0.length) ≤ (3 : Int)))
def trials : List (List Int × List Int) := [
([0], [0]),
([1, 0], [0, 1]),
([1, 2, 3, 0, 0, 0], [0, 0, 0, 1, 2, 3]),
([3, 2, 1, 3, 1, 2, 0, 0, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0, 3, 1, 2, 0, 0, 0]),
([1, 2, 0, 3, 2, 0, 1, 0, 0, 0], [0, 0, 1, 0, 0, 2, 0, 3, 2, 1]),
([0, 0, 3, 3, 3, 1, 0, 1, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0, 3, 0, 3, 1, 1, 0]),
([1, 2, 3, 1, 0, 0, 0, 0], [0, 0, 0, 0, 2, 3, 1, 0])]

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

end Jd5b5f56b31d42a94f50a
namespace Jf2a49536ab0cc13fb5e1
structure State where
  r0 : List Int
def initial : State := ⟨([] : List Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if (decide (x = (0 : Int))) then s.r0.tail else (if (decide ((Int.ofNat s.r0.length) ≥ (3 : Int))) then (s.r0.tail ++ ([x] : List Int)) else (s.r0 ++ ([x] : List Int))))⟩, (if (decide (x = (0 : Int))) then (s.r0.headD 0) else (0 : Int)))
def invariant (s : State) : Bool := (decide ((Int.ofNat s.r0.length) ≤ (3 : Int)))
def trials : List (List Int × List Int) := [
([0], [0]),
([1, 0], [0, 1]),
([1, 2, 3, 0, 0, 0], [0, 0, 0, 1, 2, 3]),
([3, 2, 1, 3, 1, 2, 0, 0, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0, 3, 1, 2, 0, 0, 0]),
([1, 2, 0, 3, 2, 0, 1, 0, 0, 0], [0, 0, 1, 0, 0, 2, 0, 3, 2, 1]),
([0, 0, 3, 3, 3, 1, 0, 1, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0, 3, 0, 3, 1, 1, 0]),
([3, 2, 3, 3, 0, 1, 0, 0], [0, 0, 0, 0, 2, 0, 3, 3])]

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

end Jf2a49536ab0cc13fb5e1
namespace J0819f144958014e369c8
structure State where
  r0 : Int
  r1 : List Int
def initial : State := ⟨(0 : Int),([] : List Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if ((decide (x = (0 : Int))) && (decide ((Int.ofNat s.r1.length) > (0 : Int)))) then ((s.r0 + (1 : Int)) % (3 : Int)) else s.r0),(if (decide (x > (0 : Int))) then (s.r1 ++ ([x] : List Int)) else (if (decide (s.r0 = (2 : Int))) then s.r1.tail else (s.r1.erase (s.r1.min?.getD 0))))⟩, (if (decide (x > (0 : Int))) then (0 : Int) else (if (decide (s.r0 = (2 : Int))) then (s.r1.headD 0) else (s.r1.min?.getD 0))))
def invariant (s : State) : Bool := ((decide (s.r0 ≥ (0 : Int))) && (decide (s.r0 < (3 : Int))))
def trials : List (List Int × List Int) := [
([0], [0]),
([1, 0], [0, 1]),
([1, 2, 3, 0, 0, 0], [0, 0, 0, 1, 2, 3]),
([3, 2, 1, 3, 1, 2, 0, 0, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0, 1, 1, 3, 2, 2, 3]),
([1, 2, 0, 3, 2, 0, 1, 0, 0, 0], [0, 0, 1, 0, 0, 2, 0, 3, 1, 2]),
([0, 0, 3, 3, 3, 1, 0, 1, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0, 1, 0, 1, 3, 3, 3]),
([0, 3, 2, 2, 1, 0, 0, 1, 0, 0, 0], [0, 0, 0, 0, 0, 1, 2, 0, 3, 1, 2])]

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

end J0819f144958014e369c8
namespace J8d1298b31932dfa26d49
structure State where
  r0 : Int
  r1 : List Int
def initial : State := ⟨(0 : Int),([] : List Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if ((decide (x = (0 : Int))) && (decide ((Int.ofNat s.r1.length) > (0 : Int)))) then ((s.r0 + (1 : Int)) % (3 : Int)) else s.r0),(if (decide (x > (0 : Int))) then (s.r1 ++ ([x] : List Int)) else (if (decide (s.r0 = (2 : Int))) then s.r1.tail else (s.r1.erase (s.r1.min?.getD 0))))⟩, (if (decide (x > (0 : Int))) then (0 : Int) else (if (decide (s.r0 = (2 : Int))) then (s.r1.headD 0) else (s.r1.min?.getD 0))))
def invariant (s : State) : Bool := ((decide (s.r0 ≥ (0 : Int))) && (decide (s.r0 < (3 : Int))))
def trials : List (List Int × List Int) := [
([0], [0]),
([1, 0], [0, 1]),
([1, 2, 3, 0, 0, 0], [0, 0, 0, 1, 2, 3]),
([3, 2, 1, 3, 1, 2, 0, 0, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0, 1, 1, 3, 2, 2, 3]),
([1, 2, 0, 3, 2, 0, 1, 0, 0, 0], [0, 0, 1, 0, 0, 2, 0, 3, 1, 2]),
([0, 0, 3, 3, 3, 1, 0, 1, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0, 1, 0, 1, 3, 3, 3]),
([2, 0, 1, 3, 0, 2, 0, 1, 0, 0, 3], [0, 2, 0, 0, 1, 0, 3, 0, 1, 2, 0])]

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

end J8d1298b31932dfa26d49
namespace J9f5cca1f2b6827da9def
structure State where
  r0 : Int
  r1 : Int
def initial : State := ⟨(0 : Int),(3 : Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if ((decide (x = (2 : Int))) && (decide (s.r1 > (0 : Int)))) then (s.r0 + (1 : Int)) else (if (decide (x = (3 : Int))) then (max (0 : Int) (s.r0 - (1 : Int))) else s.r0)),(if ((decide (x = (1 : Int))) || ((decide (x = (3 : Int))) && (decide (s.r0 > (0 : Int))))) then (s.r1 + (1 : Int)) else (if ((decide (x = (0 : Int))) || (decide (x = (2 : Int)))) then (max (0 : Int) (s.r1 - (1 : Int))) else s.r1))⟩, (if ((decide (x = (1 : Int))) || ((decide (x = (3 : Int))) && (decide (s.r0 > (0 : Int))))) then (s.r1 + (1 : Int)) else (if ((decide (x = (0 : Int))) || (decide (x = (2 : Int)))) then (max (0 : Int) (s.r1 - (1 : Int))) else s.r1)))
def invariant (s : State) : Bool := ((decide (s.r1 ≥ (0 : Int))) && (decide (s.r0 ≥ (0 : Int))))
def trials : List (List Int × List Int) := [
([4], [3]),
([1, 0, 0], [4, 3, 2]),
([0, 0, 0, 0, 1], [2, 1, 0, 0, 1]),
([2, 2, 2, 2, 3, 3, 3, 3, 3], [2, 1, 0, 0, 1, 2, 3, 3, 3]),
([0, 0, 0, 2, 2, 1, 4, 1, 3, 1, 3, 0], [2, 1, 0, 0, 0, 1, 1, 2, 2, 3, 3, 2]),
([2, 0, 0, 3, 2, 0, 1, 3, 4, 0, 1], [2, 1, 0, 1, 0, 0, 1, 2, 2, 1, 2]),
([1, 1, 2, 2, 2, 2, 2, 3, 3, 3, 3, 3], [4, 5, 4, 3, 2, 1, 0, 1, 2, 3, 4, 5])]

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

end J9f5cca1f2b6827da9def
namespace J2bfe9da080514b237aad
structure State where
  r0 : Int
  r1 : Int
  r2 : Int
  r3 : Int
def initial : State := ⟨(0 : Int),(0 : Int),(3 : Int),(0 : Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨s.r1,(if ((decide (x = (3 : Int))) && (decide (s.r3 > (0 : Int)))) then (1 : Int) else (0 : Int)),(if (decide (x = (1 : Int))) then ((s.r2 + s.r0) + (1 : Int)) else (if ((decide (x = (0 : Int))) || (decide (x = (2 : Int)))) then (max (0 : Int) ((s.r2 + s.r0) - (1 : Int))) else (s.r2 + s.r0))),(if ((decide (x = (2 : Int))) && (decide ((s.r2 + s.r0) > (0 : Int)))) then (s.r3 + (1 : Int)) else (if (decide (x = (3 : Int))) then (max (0 : Int) (s.r3 - (1 : Int))) else s.r3))⟩, (if (decide (x = (1 : Int))) then ((s.r2 + s.r0) + (1 : Int)) else (if ((decide (x = (0 : Int))) || (decide (x = (2 : Int)))) then (max (0 : Int) ((s.r2 + s.r0) - (1 : Int))) else (s.r2 + s.r0))))
def invariant (s : State) : Bool := ((decide (s.r2 ≥ (0 : Int))) && (decide (s.r3 ≥ (0 : Int))) && ((decide (s.r0 = (0 : Int))) || (decide (s.r0 = (1 : Int)))) && ((decide (s.r1 = (0 : Int))) || (decide (s.r1 = (1 : Int)))))
def trials : List (List Int × List Int) := [
([4], [3]),
([1, 0, 0], [4, 3, 2]),
([0, 0, 0, 0, 1], [2, 1, 0, 0, 1]),
([2, 2, 2, 2, 3, 3, 3, 3, 3], [2, 1, 0, 0, 0, 0, 1, 2, 3]),
([0, 0, 0, 2, 2, 1, 4, 1, 3, 1, 3, 0], [2, 1, 0, 0, 0, 1, 1, 2, 2, 3, 3, 2]),
([2, 0, 0, 3, 2, 0, 1, 3, 4, 0, 1], [2, 1, 0, 0, 0, 0, 1, 1, 1, 0, 1]),
([2, 2, 2, 2, 3, 4, 4, 3, 4, 4], [2, 1, 0, 0, 0, 0, 1, 1, 1, 2])]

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

end J2bfe9da080514b237aad
namespace Jd39cdd9dedfbaa92c350
structure State where
  r0 : Int
  r1 : Int
  r2 : Int
  r3 : Int
def initial : State := ⟨(0 : Int),(0 : Int),(3 : Int),(0 : Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨s.r1,(if ((decide (x = (3 : Int))) && (decide (s.r3 > (0 : Int)))) then (1 : Int) else (0 : Int)),(if (decide (x = (1 : Int))) then ((s.r2 + s.r0) + (1 : Int)) else (if ((decide (x = (0 : Int))) || (decide (x = (2 : Int)))) then (max (0 : Int) ((s.r2 + s.r0) - (1 : Int))) else (s.r2 + s.r0))),(if ((decide (x = (2 : Int))) && (decide ((s.r2 + s.r0) > (0 : Int)))) then (s.r3 + (1 : Int)) else (if (decide (x = (3 : Int))) then (max (0 : Int) (s.r3 - (1 : Int))) else s.r3))⟩, (if (decide (x = (1 : Int))) then ((s.r2 + s.r0) + (1 : Int)) else (if ((decide (x = (0 : Int))) || (decide (x = (2 : Int)))) then (max (0 : Int) ((s.r2 + s.r0) - (1 : Int))) else (s.r2 + s.r0))))
def invariant (s : State) : Bool := ((decide (s.r2 ≥ (0 : Int))) && (decide (s.r3 ≥ (0 : Int))) && ((decide (s.r0 = (0 : Int))) || (decide (s.r0 = (1 : Int)))) && ((decide (s.r1 = (0 : Int))) || (decide (s.r1 = (1 : Int)))))
def trials : List (List Int × List Int) := [
([4], [3]),
([1, 0, 0], [4, 3, 2]),
([0, 0, 0, 0, 1], [2, 1, 0, 0, 1]),
([2, 2, 2, 2, 3, 3, 3, 3, 3], [2, 1, 0, 0, 0, 0, 1, 2, 3]),
([0, 0, 0, 2, 2, 1, 4, 1, 3, 1, 3, 0], [2, 1, 0, 0, 0, 1, 1, 2, 2, 3, 3, 2]),
([2, 0, 0, 3, 2, 0, 1, 3, 4, 0, 1], [2, 1, 0, 0, 0, 0, 1, 1, 1, 0, 1]),
([0, 0, 2, 3, 2, 2, 3, 1, 2, 1], [2, 1, 0, 0, 0, 0, 0, 1, 1, 2])]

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

end Jd39cdd9dedfbaa92c350
namespace J75dd1bafcc7e11a966e9
structure State where
  r0 : Int
  r1 : Int
def initial : State := ⟨(0 : Int),(3 : Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if ((decide (x = (2 : Int))) && (decide (s.r1 > (0 : Int))) && (decide (s.r0 < (3 : Int)))) then (s.r0 + (1 : Int)) else (if (decide (x = (3 : Int))) then (max (0 : Int) (s.r0 - (2 : Int))) else s.r0)),(if (decide (x = (1 : Int))) then (s.r1 + (1 : Int)) else (if ((decide (x = (0 : Int))) || ((decide (x = (2 : Int))) && (decide (s.r0 < (3 : Int))))) then (max (0 : Int) (s.r1 - (1 : Int))) else (if (decide (x = (3 : Int))) then (s.r1 + (min (2 : Int) s.r0)) else s.r1)))⟩, (if (decide (x = (1 : Int))) then (s.r1 + (1 : Int)) else (if ((decide (x = (0 : Int))) || ((decide (x = (2 : Int))) && (decide (s.r0 < (3 : Int))))) then (max (0 : Int) (s.r1 - (1 : Int))) else (if (decide (x = (3 : Int))) then (s.r1 + (min (2 : Int) s.r0)) else s.r1))))
def invariant (s : State) : Bool := ((decide (s.r1 ≥ (0 : Int))) && (decide (s.r0 ≥ (0 : Int))) && (decide (s.r0 ≤ (3 : Int))))
def trials : List (List Int × List Int) := [
([4], [3]),
([1, 0, 0], [4, 3, 2]),
([0, 0, 0, 0, 1], [2, 1, 0, 0, 1]),
([2, 2, 2, 2, 3, 3, 3, 3, 3], [2, 1, 0, 0, 2, 3, 3, 3, 3]),
([0, 0, 0, 2, 2, 1, 4, 1, 3, 1, 3, 0], [2, 1, 0, 0, 0, 1, 1, 2, 2, 3, 3, 2]),
([2, 0, 0, 3, 2, 0, 1, 3, 4, 0, 1], [2, 1, 0, 1, 0, 0, 1, 2, 2, 1, 2]),
([1, 1, 2, 2, 2, 2, 2, 3, 4, 3, 3], [4, 5, 4, 3, 2, 2, 2, 4, 4, 5, 5])]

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

end J75dd1bafcc7e11a966e9
namespace J8a5ad1e798300c639a5e
structure State where
  r0 : Int
  r1 : Int
  r2 : Int
  r3 : Int
def initial : State := ⟨(0 : Int),(3 : Int),(0 : Int),(0 : Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if ((decide (x ≠ (3 : Int))) || (decide ((s.r3 + s.r0) = (2 : Int)))) then s.r2 else (0 : Int)),(if (decide (x = (3 : Int))) then (s.r1 + (min (2 : Int) ((s.r3 + s.r0) + s.r2))) else (if (decide (x = (1 : Int))) then ((s.r1 + s.r3) + (1 : Int)) else (if ((decide (x = (0 : Int))) || (decide (x = (2 : Int)))) then (max (0 : Int) ((s.r1 + s.r3) - (1 : Int))) else (s.r1 + s.r3)))),(if ((decide (x = (2 : Int))) && (decide ((s.r1 + s.r3) > (0 : Int)))) then (1 : Int) else (0 : Int)),(if (decide (x = (3 : Int))) then (0 : Int) else s.r0)⟩, (if (decide (x = (3 : Int))) then (s.r1 + (min (2 : Int) ((s.r3 + s.r0) + s.r2))) else (if (decide (x = (1 : Int))) then ((s.r1 + s.r3) + (1 : Int)) else (if ((decide (x = (0 : Int))) || (decide (x = (2 : Int)))) then (max (0 : Int) ((s.r1 + s.r3) - (1 : Int))) else (s.r1 + s.r3)))))
def invariant (s : State) : Bool := ((decide (s.r1 ≥ (0 : Int))) && ((decide (s.r3 = (0 : Int))) || (decide (s.r3 = (1 : Int)))) && ((decide (s.r0 = (0 : Int))) || (decide (s.r0 = (1 : Int)))) && ((decide (s.r2 = (0 : Int))) || (decide (s.r2 = (1 : Int)))))
def trials : List (List Int × List Int) := [
([4], [3]),
([1, 0, 0], [4, 3, 2]),
([0, 0, 0, 0, 1], [2, 1, 0, 0, 1]),
([2, 2, 2, 2, 3, 3, 3, 3, 3], [2, 1, 0, 0, 2, 3, 3, 3, 3]),
([0, 0, 0, 2, 2, 1, 4, 1, 3, 1, 3, 0], [2, 1, 0, 0, 0, 1, 1, 2, 2, 3, 3, 2]),
([2, 0, 0, 3, 2, 0, 1, 3, 4, 0, 1], [2, 1, 0, 1, 0, 0, 1, 2, 2, 1, 2]),
([2, 1, 2, 2, 2, 3, 4, 4, 0, 4, 0], [2, 3, 2, 2, 1, 3, 3, 4, 3, 3, 2])]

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

end J8a5ad1e798300c639a5e
namespace Ja0d77c0537478935418e
structure State where
  r0 : List Int
def initial : State := ⟨([] : List Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if (decide (x > (0 : Int))) then (s.r0 ++ ([x] : List Int)) else (s.r0.erase (s.r0.min?.getD 0)))⟩, (if (decide (x > (0 : Int))) then (0 : Int) else (s.r0.min?.getD 0)))
def invariant (s : State) : Bool := (decide ((Int.ofNat s.r0.length) = (((Int.ofNat (s.r0.count (1 : Int))) + (Int.ofNat (s.r0.count (2 : Int)))) + (Int.ofNat (s.r0.count (3 : Int))))))
def trials : List (List Int × List Int) := [
([0], [0]),
([1, 0], [0, 1]),
([1, 2, 3, 0, 0, 0], [0, 0, 0, 1, 2, 3]),
([3, 2, 1, 1, 3, 2, 3, 2, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 2, 2]),
([3, 3, 2, 1, 2, 1, 0, 0, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0, 1, 1, 2, 2, 3, 3]),
([0, 0, 3, 0, 2, 1, 3, 0, 0, 0, 0, 1], [0, 0, 0, 3, 0, 0, 0, 1, 2, 3, 0, 0]),
([3, 3, 0, 1, 0, 2, 0, 0, 0], [0, 0, 3, 0, 1, 0, 2, 3, 0])]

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

end Ja0d77c0537478935418e
namespace J9cd0ddb29f806d14a991
structure State where
  r0 : List Int
def initial : State := ⟨([] : List Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if (decide (x > (0 : Int))) then ((if (decide ((Int.ofNat s.r0.length) ≥ (3 : Int))) then s.r0.tail else s.r0) ++ ([x] : List Int)) else s.r0.tail)⟩, (if (decide (x > (0 : Int))) then (0 : Int) else (s.r0.headD 0)))
def invariant (s : State) : Bool := (decide ((Int.ofNat s.r0.length) ≤ (3 : Int)))
def trials : List (List Int × List Int) := [
([0], [0]),
([1, 0], [0, 1]),
([1, 2, 3, 0, 0, 0], [0, 0, 0, 1, 2, 3]),
([3, 2, 1, 1, 3, 2, 3, 2, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0, 0, 0, 2, 3, 2, 0]),
([3, 3, 2, 1, 2, 1, 0, 0, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0, 1, 2, 1, 0, 0, 0]),
([0, 0, 3, 0, 2, 1, 3, 0, 0, 0, 0, 1], [0, 0, 0, 3, 0, 0, 0, 2, 1, 3, 0, 0]),
([1, 2, 3, 0, 1, 1, 3, 0, 0, 0, 0], [0, 0, 0, 1, 0, 0, 0, 1, 1, 3, 0])]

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

end J9cd0ddb29f806d14a991
namespace Jdd45246dbc82c486c810
structure State where
  r0 : List Int
def initial : State := ⟨([] : List Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if (decide (x = (0 : Int))) then s.r0.tail else ((if (decide ((Int.ofNat s.r0.length) ≥ (3 : Int))) then s.r0.tail else s.r0) ++ ([x] : List Int)))⟩, (if (decide (x = (0 : Int))) then (s.r0.headD 0) else (0 : Int)))
def invariant (s : State) : Bool := (decide ((Int.ofNat s.r0.length) ≤ (3 : Int)))
def trials : List (List Int × List Int) := [
([0], [0]),
([1, 0], [0, 1]),
([1, 2, 3, 0, 0, 0], [0, 0, 0, 1, 2, 3]),
([3, 2, 1, 1, 3, 2, 3, 2, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0, 0, 0, 2, 3, 2, 0]),
([3, 3, 2, 1, 2, 1, 0, 0, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0, 1, 2, 1, 0, 0, 0]),
([0, 0, 3, 0, 2, 1, 3, 0, 0, 0, 0, 1], [0, 0, 0, 3, 0, 0, 0, 2, 1, 3, 0, 0]),
([2, 1, 2, 2, 0, 1, 0, 2, 2, 0, 1], [0, 0, 0, 0, 1, 0, 2, 0, 0, 1, 0])]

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

end Jdd45246dbc82c486c810
namespace Je44733c27fdd8fa62b7e
structure State where
  r0 : Int
  r1 : List Int
def initial : State := ⟨(0 : Int),([] : List Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if ((decide (x = (0 : Int))) && (decide ((Int.ofNat s.r1.length) > (0 : Int)))) then ((s.r0 + (1 : Int)) % (3 : Int)) else s.r0),(if (decide (x > (0 : Int))) then (s.r1 ++ ([x] : List Int)) else (if (decide (s.r0 = (2 : Int))) then s.r1.tail else (s.r1.erase (s.r1.min?.getD 0))))⟩, (if (decide (x > (0 : Int))) then (0 : Int) else (if (decide (s.r0 = (2 : Int))) then (s.r1.headD 0) else (s.r1.min?.getD 0))))
def invariant (s : State) : Bool := ((decide (s.r0 ≥ (0 : Int))) && (decide (s.r0 < (3 : Int))) && (decide ((((Int.ofNat (s.r1.count (1 : Int))) + (Int.ofNat (s.r1.count (2 : Int)))) + (Int.ofNat (s.r1.count (3 : Int)))) = (Int.ofNat s.r1.length))))
def trials : List (List Int × List Int) := [
([0], [0]),
([1, 0], [0, 1]),
([1, 2, 3, 0, 0, 0], [0, 0, 0, 1, 2, 3]),
([3, 2, 1, 1, 3, 2, 3, 2, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 3, 2]),
([3, 3, 2, 1, 2, 1, 0, 0, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0, 1, 1, 3, 2, 2, 3]),
([0, 0, 3, 0, 2, 1, 3, 0, 0, 0, 0, 1], [0, 0, 0, 3, 0, 0, 0, 1, 2, 3, 0, 0]),
([0, 1, 0, 3, 2, 1, 0, 0, 0], [0, 0, 1, 0, 0, 0, 1, 3, 2])]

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

end Je44733c27fdd8fa62b7e
namespace J2cd38ecff397cfad413f
structure State where
  r0 : Int
  r1 : Int
def initial : State := ⟨(3 : Int),(0 : Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if ((decide (x = (1 : Int))) || ((decide (x = (3 : Int))) && (decide (s.r1 > (0 : Int))))) then (s.r0 + (1 : Int)) else (if (((decide (x = (0 : Int))) || (decide (x = (2 : Int)))) && (decide (s.r0 > (0 : Int)))) then (s.r0 - (1 : Int)) else s.r0)),(if ((decide (x = (2 : Int))) && (decide (s.r0 > (0 : Int)))) then (s.r1 + (1 : Int)) else (if ((decide (x = (3 : Int))) && (decide (s.r1 > (0 : Int)))) then (s.r1 - (1 : Int)) else s.r1))⟩, (if ((decide (x = (1 : Int))) || ((decide (x = (3 : Int))) && (decide (s.r1 > (0 : Int))))) then (s.r0 + (1 : Int)) else (if (((decide (x = (0 : Int))) || (decide (x = (2 : Int)))) && (decide (s.r0 > (0 : Int)))) then (s.r0 - (1 : Int)) else s.r0)))
def invariant (s : State) : Bool := ((decide (s.r0 ≥ (0 : Int))) && (decide (s.r1 ≥ (0 : Int))))
def trials : List (List Int × List Int) := [
([4], [3]),
([1, 0, 0], [4, 3, 2]),
([0, 0, 0, 0, 1], [2, 1, 0, 0, 1]),
([2, 2, 2, 2, 2, 3, 3, 3], [2, 1, 0, 0, 0, 1, 2, 3]),
([0, 0, 0, 2, 2, 1, 1, 1, 1], [2, 1, 0, 0, 0, 1, 2, 3, 4]),
([2, 2, 0, 0, 0, 1, 3, 1, 0, 4], [2, 1, 0, 0, 0, 1, 2, 3, 2, 2]),
([2, 2, 2, 2, 3, 3, 3, 3], [2, 1, 0, 0, 1, 2, 3, 3])]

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

end J2cd38ecff397cfad413f
namespace J75a5accac5dba8ce91b1
structure State where
  r0 : Int
  r1 : Int
def initial : State := ⟨(3 : Int),(0 : Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if ((decide (x = (1 : Int))) || ((decide (x = (3 : Int))) && (decide (s.r1 > (0 : Int))))) then (s.r0 + (1 : Int)) else (if ((decide (s.r0 > (0 : Int))) && ((decide (x = (0 : Int))) || (decide (x = (2 : Int))))) then (s.r0 - (1 : Int)) else s.r0)),(if ((decide (x = (2 : Int))) && (decide (s.r0 > (0 : Int)))) then (s.r1 + (1 : Int)) else (if ((decide (x = (3 : Int))) && (decide (s.r1 > (0 : Int)))) then (s.r1 - (1 : Int)) else s.r1))⟩, (if ((decide (x = (1 : Int))) || ((decide (x = (3 : Int))) && (decide (s.r1 > (0 : Int))))) then (s.r0 + (1 : Int)) else (if ((decide (s.r0 > (0 : Int))) && ((decide (x = (0 : Int))) || (decide (x = (2 : Int))))) then (s.r0 - (1 : Int)) else s.r0)))
def invariant (s : State) : Bool := ((decide (s.r0 ≥ (0 : Int))) && (decide (s.r1 ≥ (0 : Int))))
def trials : List (List Int × List Int) := [
([4], [3]),
([1, 0, 0], [4, 3, 2]),
([0, 0, 0, 0, 1], [2, 1, 0, 0, 1]),
([2, 2, 2, 2, 2, 3, 3, 3], [2, 1, 0, 0, 0, 1, 2, 3]),
([0, 0, 0, 2, 2, 1, 1, 1, 1], [2, 1, 0, 0, 0, 1, 2, 3, 4]),
([2, 2, 0, 0, 0, 1, 3, 1, 0, 4], [2, 1, 0, 0, 0, 1, 2, 3, 2, 2]),
([1, 2, 2, 2, 2, 2, 3, 1], [4, 3, 2, 1, 0, 0, 1, 2])]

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

end J75a5accac5dba8ce91b1
namespace Jb7948abf01271dee1b82
structure State where
  r0 : Int
  r1 : Int
  r2 : Int
def initial : State := ⟨(0 : Int),(3 : Int),(0 : Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if ((decide (x = (2 : Int))) && (decide (s.r1 > (0 : Int))) && (decide (s.r2 = (0 : Int)))) then (s.r0 + (1 : Int)) else (if ((decide (x = (3 : Int))) && (decide (s.r2 = (0 : Int))) && (decide (s.r0 > (0 : Int)))) then (s.r0 - (1 : Int)) else s.r0)),(if ((decide (x = (1 : Int))) || ((decide (x = (3 : Int))) && (decide (s.r2 = (0 : Int))) && (decide (s.r0 > (0 : Int))))) then (s.r1 + (1 : Int)) else (if ((decide (s.r1 > (0 : Int))) && ((decide (x = (2 : Int))) || ((decide (x = (0 : Int))) && (decide (s.r2 = (0 : Int)))))) then (s.r1 - (1 : Int)) else s.r1)),(if ((decide (s.r1 = (0 : Int))) && ((decide (x = (0 : Int))) || (decide (x = (2 : Int))))) then (s.r2 + (1 : Int)) else (if ((decide (s.r2 > (0 : Int))) && ((decide (x = (3 : Int))) || (((decide (x = (0 : Int))) || (decide (x = (2 : Int)))) && (decide (s.r1 > (0 : Int)))))) then (s.r2 - (1 : Int)) else s.r2))⟩, (if ((decide (x = (1 : Int))) || ((decide (x = (3 : Int))) && (decide (s.r2 = (0 : Int))) && (decide (s.r0 > (0 : Int))))) then (s.r1 + (1 : Int)) else (if ((decide (s.r1 > (0 : Int))) && ((decide (x = (2 : Int))) || ((decide (x = (0 : Int))) && (decide (s.r2 = (0 : Int)))))) then (s.r1 - (1 : Int)) else s.r1)))
def invariant (s : State) : Bool := ((decide (s.r1 ≥ (0 : Int))) && (decide (s.r0 ≥ (0 : Int))) && (decide (s.r2 ≥ (0 : Int))))
def trials : List (List Int × List Int) := [
([4], [3]),
([1, 0, 0], [4, 3, 2]),
([0, 0, 0, 0, 1], [2, 1, 0, 0, 1]),
([2, 2, 2, 2, 2, 3, 3, 3], [2, 1, 0, 0, 0, 0, 0, 1]),
([0, 0, 0, 2, 2, 1, 1, 1, 1], [2, 1, 0, 0, 0, 1, 2, 3, 4]),
([2, 2, 0, 0, 0, 1, 3, 1, 0, 4], [2, 1, 0, 0, 0, 1, 1, 2, 2, 2]),
([0, 0, 0, 2, 1, 2, 3, 3], [2, 1, 0, 0, 1, 0, 0, 0])]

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

end Jb7948abf01271dee1b82
namespace Ja6fd20725c528914863e
structure State where
  r0 : Int
  r1 : Int
  r2 : Int
def initial : State := ⟨(0 : Int),(3 : Int),(0 : Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if ((decide (x = (2 : Int))) && (decide (s.r1 > (0 : Int)))) then (s.r0 + (1 : Int)) else (if ((decide (x = (3 : Int))) && (decide (s.r2 = (0 : Int))) && (decide (s.r0 > (0 : Int)))) then (s.r0 - (1 : Int)) else s.r0)),(if ((decide (x = (1 : Int))) || ((decide (x = (3 : Int))) && (decide (s.r2 = (0 : Int))) && (decide (s.r0 > (0 : Int))))) then (s.r1 + (1 : Int)) else (if ((decide (s.r1 > (0 : Int))) && ((decide (x = (2 : Int))) || ((decide (x = (0 : Int))) && (decide (s.r2 = (0 : Int)))))) then (s.r1 - (1 : Int)) else s.r1)),(if ((decide (s.r1 = (0 : Int))) && ((decide (x = (0 : Int))) || (decide (x = (2 : Int))))) then (s.r2 + (1 : Int)) else (if ((decide (s.r2 > (0 : Int))) && ((decide (x = (3 : Int))) || ((decide (x = (0 : Int))) && (decide (s.r1 > (0 : Int)))))) then (s.r2 - (1 : Int)) else s.r2))⟩, (if ((decide (x = (1 : Int))) || ((decide (x = (3 : Int))) && (decide (s.r2 = (0 : Int))) && (decide (s.r0 > (0 : Int))))) then (s.r1 + (1 : Int)) else (if ((decide (s.r1 > (0 : Int))) && ((decide (x = (2 : Int))) || ((decide (x = (0 : Int))) && (decide (s.r2 = (0 : Int)))))) then (s.r1 - (1 : Int)) else s.r1)))
def invariant (s : State) : Bool := ((decide (s.r1 ≥ (0 : Int))) && (decide (s.r0 ≥ (0 : Int))) && (decide (s.r2 ≥ (0 : Int))))
def trials : List (List Int × List Int) := [
([4], [3]),
([1, 0, 0], [4, 3, 2]),
([0, 0, 0, 0, 1], [2, 1, 0, 0, 1]),
([2, 2, 2, 2, 2, 3, 3, 3], [2, 1, 0, 0, 0, 0, 0, 1]),
([0, 0, 0, 2, 2, 1, 1, 1, 1], [2, 1, 0, 0, 0, 1, 2, 3, 4]),
([2, 2, 0, 0, 0, 1, 3, 1, 0, 4], [2, 1, 0, 0, 0, 1, 1, 2, 2, 2]),
([0, 0, 0, 2, 1, 2, 3, 1], [2, 1, 0, 0, 1, 0, 0, 1])]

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

end Ja6fd20725c528914863e
namespace J6042dd1c2f6fc2548dfc
structure State where
  r0 : Int
  r1 : Int
def initial : State := ⟨(0 : Int),(3 : Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if ((decide (x = (2 : Int))) && (decide (s.r1 > (0 : Int))) && (decide (s.r0 < (3 : Int)))) then (s.r0 + (1 : Int)) else (if ((decide (x = (0 : Int))) && ((decide (s.r1 = (0 : Int))) || (decide (s.r0 = (3 : Int))))) then (max (0 : Int) (s.r0 - (1 : Int))) else (if (decide (x = (3 : Int))) then (max (0 : Int) (s.r0 - (2 : Int))) else s.r0))),(if (decide (x = (1 : Int))) then (s.r1 + (1 : Int)) else (if (((decide (x = (0 : Int))) && (decide (s.r1 > (0 : Int))) && (decide (s.r0 < (3 : Int)))) || ((decide (x = (2 : Int))) && (decide (s.r1 > (0 : Int))) && (decide (s.r0 < (3 : Int))))) then (s.r1 - (1 : Int)) else (if (decide (x = (3 : Int))) then (s.r1 + (min (2 : Int) s.r0)) else s.r1)))⟩, (if (decide (x = (1 : Int))) then (s.r1 + (1 : Int)) else (if (((decide (x = (0 : Int))) && (decide (s.r1 > (0 : Int))) && (decide (s.r0 < (3 : Int)))) || ((decide (x = (2 : Int))) && (decide (s.r1 > (0 : Int))) && (decide (s.r0 < (3 : Int))))) then (s.r1 - (1 : Int)) else (if (decide (x = (3 : Int))) then (s.r1 + (min (2 : Int) s.r0)) else s.r1))))
def invariant (s : State) : Bool := ((decide (s.r1 ≥ (0 : Int))) && (decide (s.r0 ≥ (0 : Int))) && (decide (s.r0 ≤ (3 : Int))))
def trials : List (List Int × List Int) := [
([4], [3]),
([1, 0, 0], [4, 3, 2]),
([0, 0, 0, 0, 1], [2, 1, 0, 0, 1]),
([2, 2, 2, 2, 2, 3, 3, 3], [2, 1, 0, 0, 0, 2, 3, 3]),
([0, 0, 0, 2, 2, 1, 1, 1, 1], [2, 1, 0, 0, 0, 1, 2, 3, 4]),
([2, 2, 0, 0, 0, 1, 3, 1, 0, 4], [2, 1, 0, 0, 0, 1, 1, 2, 1, 1]),
([1, 1, 2, 2, 2, 2, 0, 3, 3], [4, 5, 4, 3, 2, 2, 2, 4, 4])]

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

end J6042dd1c2f6fc2548dfc
namespace Jd6e82d86335a6a65c673
structure State where
  r0 : Int
  r1 : Int
def initial : State := ⟨(0 : Int),(3 : Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if ((decide (x = (2 : Int))) && (decide (s.r1 > (0 : Int)))) then (s.r0 + (1 : Int)) else (if ((decide (x = (0 : Int))) && (decide (s.r1 = (0 : Int)))) then (max (0 : Int) (s.r0 - (1 : Int))) else (if (decide (x = (3 : Int))) then (max (0 : Int) (s.r0 - (2 : Int))) else s.r0))),(if (decide (x = (1 : Int))) then (s.r1 + (1 : Int)) else (if ((decide (x = (0 : Int))) || (decide (x = (2 : Int)))) then (max (0 : Int) (s.r1 - (1 : Int))) else (if (decide (x = (3 : Int))) then (s.r1 + (min (2 : Int) s.r0)) else s.r1)))⟩, (if (decide (x = (1 : Int))) then (s.r1 + (1 : Int)) else (if ((decide (x = (0 : Int))) || (decide (x = (2 : Int)))) then (max (0 : Int) (s.r1 - (1 : Int))) else (if (decide (x = (3 : Int))) then (s.r1 + (min (2 : Int) s.r0)) else s.r1))))
def invariant (s : State) : Bool := ((decide (s.r1 ≥ (0 : Int))) && (decide (s.r0 ≥ (0 : Int))))
def trials : List (List Int × List Int) := [
([4], [3]),
([1, 0, 0], [4, 3, 2]),
([0, 0, 0, 0, 1], [2, 1, 0, 0, 1]),
([2, 2, 2, 2, 2, 3, 3, 3], [2, 1, 0, 0, 0, 2, 3, 3]),
([0, 0, 0, 2, 2, 1, 1, 1, 1], [2, 1, 0, 0, 0, 1, 2, 3, 4]),
([2, 2, 0, 0, 0, 1, 3, 1, 0, 4], [2, 1, 0, 0, 0, 1, 1, 2, 1, 1]),
([2, 2, 2, 0, 3, 2, 4, 3, 3], [2, 1, 0, 0, 2, 1, 1, 2, 2])]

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

end Jd6e82d86335a6a65c673
namespace J927137f2cc1f64003dfc
structure State where
  r0 : List Int
def initial : State := ⟨([] : List Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if (decide (x > (0 : Int))) then (s.r0 ++ ([x] : List Int)) else s.r0.tail)⟩, (if (decide (x > (0 : Int))) then (0 : Int) else (s.r0.headD 0)))
def invariant (s : State) : Bool := (!(s.r0.contains (0 : Int)))
def trials : List (List Int × List Int) := [
([0], [0]),
([1, 0], [0, 1]),
([1, 2, 3, 0, 0, 0], [0, 0, 0, 1, 2, 3]),
([1, 2, 0], [0, 0, 1]),
([1, 2, 0, 3, 0], [0, 0, 1, 0, 2]),
([1, 2, 3, 3, 3, 3, 3, 3, 3, 3, 0, 0], [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 2]),
([1, 2, 3, 0], [0, 0, 0, 1])]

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

end J927137f2cc1f64003dfc
namespace Jdfeacb327bc3fbcaa897
structure State where
  r0 : List Int
def initial : State := ⟨([] : List Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if (decide (x > (0 : Int))) then (s.r0 ++ ([x] : List Int)) else s.r0.tail)⟩, (if (decide (x > (0 : Int))) then (0 : Int) else (s.r0.headD 0)))
def invariant (s : State) : Bool := (!(s.r0.contains (0 : Int)))
def trials : List (List Int × List Int) := [
([0], [0]),
([1, 0], [0, 1]),
([1, 2, 3, 0, 0, 0], [0, 0, 0, 1, 2, 3]),
([1, 2, 0], [0, 0, 1]),
([1, 2, 0, 3, 0], [0, 0, 1, 0, 2]),
([1, 2, 3, 3, 3, 3, 3, 3, 3, 3, 0, 0], [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 2]),
([3, 3, 0, 0], [0, 0, 3, 3])]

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

end Jdfeacb327bc3fbcaa897
namespace Jb0384573c1837be4ecb5
structure State where
  r0 : List Int
def initial : State := ⟨([] : List Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if ((decide (x > (0 : Int))) && (decide ((Int.ofNat s.r0.length) < (2 : Int)))) then (s.r0 ++ ([x] : List Int)) else (if (decide (x > (0 : Int))) then (s.r0.tail ++ ([x] : List Int)) else s.r0.tail))⟩, (if (decide (x > (0 : Int))) then (0 : Int) else (s.r0.headD 0)))
def invariant (s : State) : Bool := (decide ((Int.ofNat s.r0.length) ≤ (2 : Int)))
def trials : List (List Int × List Int) := [
([0], [0]),
([1, 0], [0, 1]),
([1, 2, 3, 0, 0, 0], [0, 0, 0, 2, 3, 0]),
([1, 2, 0], [0, 0, 1]),
([1, 2, 0, 3, 0], [0, 0, 1, 0, 2]),
([1, 2, 3, 3, 3, 3, 3, 3, 3, 3, 0, 0], [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 3, 3]),
([1, 2, 3, 3, 3, 0, 0], [0, 0, 0, 0, 0, 3, 3])]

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

end Jb0384573c1837be4ecb5
namespace J7d8737a4ae3468398af2
structure State where
  r0 : List Int
  r1 : Int
def initial : State := ⟨([] : List Int),(0 : Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if ((decide (x > (0 : Int))) && ((decide (s.r1 = (1 : Int))) || (decide ((Int.ofNat s.r0.length) < (2 : Int))))) then (s.r0 ++ ([x] : List Int)) else (if (decide (x > (0 : Int))) then (s.r0.tail ++ ([x] : List Int)) else s.r0.tail)),(if (decide (x = (0 : Int))) then (1 : Int) else s.r1)⟩, (if (decide (x > (0 : Int))) then (0 : Int) else (s.r0.headD 0)))
def invariant (s : State) : Bool := ((decide (s.r1 = (0 : Int))) || (decide (s.r1 = (1 : Int))))
def trials : List (List Int × List Int) := [
([0], [0]),
([1, 0], [0, 1]),
([1, 2, 3, 0, 0, 0], [0, 0, 0, 2, 3, 0]),
([1, 2, 0], [0, 0, 1]),
([1, 2, 0, 3, 0], [0, 0, 1, 0, 2]),
([1, 2, 3, 3, 3, 3, 3, 3, 3, 3, 0, 0], [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 3, 3]),
([0, 2, 3, 1, 0, 0, 0], [0, 0, 0, 0, 2, 3, 1])]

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

end J7d8737a4ae3468398af2
namespace J6d35c17262abf273341e
structure State where
  r0 : Int
  r1 : Int
def initial : State := ⟨(3 : Int),(0 : Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if (decide (x = (1 : Int))) then (s.r0 + (1 : Int)) else (if ((decide (x = (0 : Int))) || (decide (x = (2 : Int)))) then (max (0 : Int) (s.r0 - (1 : Int))) else (if ((decide (x = (3 : Int))) && (decide (s.r1 > (0 : Int)))) then (s.r0 + (1 : Int)) else s.r0))),(if ((decide (x = (2 : Int))) && (decide (s.r0 > (0 : Int)))) then (s.r1 + (1 : Int)) else (if ((decide (x = (3 : Int))) && (decide (s.r1 > (0 : Int)))) then (s.r1 - (1 : Int)) else s.r1))⟩, (if (decide (x = (1 : Int))) then (s.r0 + (1 : Int)) else (if ((decide (x = (0 : Int))) || (decide (x = (2 : Int)))) then (max (0 : Int) (s.r0 - (1 : Int))) else (if ((decide (x = (3 : Int))) && (decide (s.r1 > (0 : Int)))) then (s.r0 + (1 : Int)) else s.r0))))
def invariant (s : State) : Bool := ((decide (s.r0 ≥ (0 : Int))) && (decide (s.r1 ≥ (0 : Int))))
def trials : List (List Int × List Int) := [
([4], [3]),
([1, 0, 0], [4, 3, 2]),
([0, 0, 0, 0, 1], [2, 1, 0, 0, 1]),
([2], [2]),
([3], [3]),
([2, 2, 3, 3], [2, 1, 2, 3]),
([2, 3, 2], [2, 3, 2])]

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

end J6d35c17262abf273341e
namespace Jb8ba9c8bcd2ee17deaf0
structure State where
  r0 : Int
def initial : State := ⟨(3 : Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if (decide (x = (1 : Int))) then (s.r0 + (1 : Int)) else (if ((decide (x = (0 : Int))) || (decide (x = (2 : Int)))) then (max (0 : Int) (s.r0 - (1 : Int))) else s.r0))⟩, (if (decide (x = (1 : Int))) then (s.r0 + (1 : Int)) else (if ((decide (x = (0 : Int))) || (decide (x = (2 : Int)))) then (max (0 : Int) (s.r0 - (1 : Int))) else s.r0)))
def invariant (s : State) : Bool := (decide (s.r0 ≥ (0 : Int)))
def trials : List (List Int × List Int) := [
([4], [3]),
([1, 0, 0], [4, 3, 2]),
([0, 0, 0, 0, 1], [2, 1, 0, 0, 1]),
([2], [2]),
([3], [3]),
([2, 2, 3, 3], [2, 1, 1, 1]),
([3, 2], [3, 2])]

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

end Jb8ba9c8bcd2ee17deaf0
namespace Jd71a43fb3c354257c644
structure State where
  r0 : Int
def initial : State := ⟨(3 : Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if (decide (x = (1 : Int))) then (s.r0 + (1 : Int)) else (if ((decide (x = (0 : Int))) || (decide (x = (2 : Int)))) then (max (0 : Int) (s.r0 - (1 : Int))) else s.r0))⟩, (if (decide (x = (1 : Int))) then (s.r0 + (1 : Int)) else (if ((decide (x = (0 : Int))) || (decide (x = (2 : Int)))) then (max (0 : Int) (s.r0 - (1 : Int))) else s.r0)))
def invariant (s : State) : Bool := (decide (s.r0 ≥ (0 : Int)))
def trials : List (List Int × List Int) := [
([4], [3]),
([1, 0, 0], [4, 3, 2]),
([0, 0, 0, 0, 1], [2, 1, 0, 0, 1]),
([2], [2]),
([3], [3]),
([2, 2, 3, 3], [2, 1, 1, 1]),
([1, 4], [4, 4])]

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

end Jd71a43fb3c354257c644
