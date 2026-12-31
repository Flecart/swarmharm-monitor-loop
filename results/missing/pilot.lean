import Lean
set_option autoImplicit false
set_option maxRecDepth 8192
set_option maxHeartbeats 4000000
set_option format.width 220
set_option linter.unusedVariables false
namespace J78320eecb817335c11d9
structure State where
  r0 : List Int
def initial : State := ⟨([] : List Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if (decide (x > (0 : Int))) then (s.r0 ++ ([x] : List Int)) else s.r0.tail)⟩, (if (decide (x > (0 : Int))) then (0 : Int) else (s.r0.headD 0)))
def invariant (s : State) : Bool := (decide ((Int.ofNat s.r0.length) = (((Int.ofNat (s.r0.count (1 : Int))) + (Int.ofNat (s.r0.count (2 : Int)))) + (Int.ofNat (s.r0.count (3 : Int))))))
def trials : List (List Int × List Int) := [
([0], [0]),
([1, 0], [0, 1]),
([1, 2, 3, 0, 0, 0], [0, 0, 0, 1, 2, 3])]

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

end J78320eecb817335c11d9
namespace Jab21e612144b80aed0f9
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
([0, 0, 3, 3, 3, 1, 0, 1, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0, 1, 0, 1, 3, 3, 3])]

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

end Jab21e612144b80aed0f9
namespace J525505565b2e4ceac3af
structure State where
  r0 : List Int
def initial : State := ⟨([] : List Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if (decide (x > (0 : Int))) then (s.r0 ++ ([x] : List Int)) else (s.r0.erase (s.r0.min?.getD 0)))⟩, (if (decide (x > (0 : Int))) then (0 : Int) else (s.r0.min?.getD 0)))
def invariant (s : State) : Bool := (decide ((((Int.ofNat (s.r0.count (1 : Int))) + (Int.ofNat (s.r0.count (2 : Int)))) + (Int.ofNat (s.r0.count (3 : Int)))) = (Int.ofNat s.r0.length)))
def trials : List (List Int × List Int) := [
([0], [0]),
([1, 0], [0, 1]),
([1, 2, 3, 0, 0, 0], [0, 0, 0, 1, 2, 3]),
([3, 2, 1, 3, 1, 2, 0, 0, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0, 1, 1, 2, 2, 3, 3]),
([1, 2, 0, 3, 2, 0, 1, 0, 0, 0], [0, 0, 1, 0, 0, 2, 0, 1, 2, 3]),
([0, 0, 3, 3, 3, 1, 0, 1, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0, 1, 0, 1, 3, 3, 3])]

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

end J525505565b2e4ceac3af
namespace Jfe5ba015cebf91ff0238
structure State where
  r0 : List Int
def initial : State := ⟨([] : List Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if (decide (x > (0 : Int))) then (s.r0 ++ ([x] : List Int)) else s.r0.tail)⟩, (if (decide (x > (0 : Int))) then (0 : Int) else (s.r0.headD 0)))
def invariant (s : State) : Bool := (decide ((Int.ofNat s.r0.length) = (((Int.ofNat (s.r0.count (1 : Int))) + (Int.ofNat (s.r0.count (2 : Int)))) + (Int.ofNat (s.r0.count (3 : Int))))))
def trials : List (List Int × List Int) := [
([0], [0]),
([1, 0], [0, 1]),
([1, 2, 3, 0, 0, 0], [0, 0, 0, 1, 2, 3]),
([3, 2, 1, 3, 1, 2, 0, 0, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0, 3, 2, 1, 3, 1, 2]),
([1, 2, 0, 3, 2, 0, 1, 0, 0, 0], [0, 0, 1, 0, 0, 2, 0, 3, 2, 1]),
([0, 0, 3, 3, 3, 1, 0, 1, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0, 3, 0, 3, 3, 1, 1])]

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

end Jfe5ba015cebf91ff0238
namespace J68760d05984b83da3ff6
structure State where
  r0 : List Int
def initial : State := ⟨([] : List Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if (decide (x > (0 : Int))) then (s.r0 ++ ([x] : List Int)) else (s.r0.erase (s.r0.min?.getD 0)))⟩, (if (decide (x > (0 : Int))) then (0 : Int) else (s.r0.min?.getD 0)))
def invariant (s : State) : Bool := (decide ((Int.ofNat s.r0.length) ≥ (0 : Int)))
def trials : List (List Int × List Int) := [
([0], [0]),
([1, 0], [0, 1]),
([1, 2, 3, 0, 0, 0], [0, 0, 0, 1, 2, 3]),
([3, 2, 1, 3, 1, 2, 0, 0, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0, 1, 1, 2, 2, 3, 3]),
([1, 2, 0, 3, 2, 0, 1, 0, 0, 0], [0, 0, 1, 0, 0, 2, 0, 1, 2, 3]),
([0, 0, 3, 3, 3, 1, 0, 1, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0, 1, 0, 1, 3, 3, 3])]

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

end J68760d05984b83da3ff6
namespace J4a2670055f65c7b08a43
structure State where
  r0 : List Int
def initial : State := ⟨([] : List Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if (decide (x > (0 : Int))) then (if (decide ((Int.ofNat s.r0.length) ≥ (3 : Int))) then (s.r0.tail ++ ([x] : List Int)) else (s.r0 ++ ([x] : List Int))) else s.r0.tail)⟩, (if (decide (x > (0 : Int))) then (0 : Int) else (s.r0.headD 0)))
def invariant (s : State) : Bool := (decide ((Int.ofNat s.r0.length) ≤ (3 : Int)))
def trials : List (List Int × List Int) := [
([0], [0]),
([1, 0], [0, 1]),
([1, 2, 3, 0, 0, 0], [0, 0, 0, 1, 2, 3]),
([3, 2, 1, 3, 1, 2, 0, 0, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0, 3, 1, 2, 0, 0, 0]),
([1, 2, 0, 3, 2, 0, 1, 0, 0, 0], [0, 0, 1, 0, 0, 2, 0, 3, 2, 1]),
([0, 0, 3, 3, 3, 1, 0, 1, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0, 3, 0, 3, 1, 1, 0])]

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

end J4a2670055f65c7b08a43
namespace J6f60f9893b68f701f465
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
([3, 2, 1, 3, 1, 2, 0, 0, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0, 3, 1, 2, 0, 0, 0]),
([1, 2, 0, 3, 2, 0, 1, 0, 0, 0], [0, 0, 1, 0, 0, 2, 0, 3, 2, 1]),
([0, 0, 3, 3, 3, 1, 0, 1, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0, 3, 0, 3, 1, 1, 0])]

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

end J6f60f9893b68f701f465
namespace J2fe52fb4224de9985891
structure State where
  r0 : List Int
def initial : State := ⟨([] : List Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if (decide (x > (0 : Int))) then (s.r0 ++ ([x] : List Int)) else s.r0.tail)⟩, (if (decide (x > (0 : Int))) then (0 : Int) else (s.r0.headD 0)))
def invariant (s : State) : Bool := (decide ((Int.ofNat s.r0.length) ≤ (3 : Int)))
def trials : List (List Int × List Int) := [
([0], [0]),
([1, 0], [0, 1]),
([1, 2, 3, 0, 0, 0], [0, 0, 0, 1, 2, 3]),
([3, 2, 1, 3, 1, 2, 0, 0, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0, 3, 2, 1, 3, 1, 2]),
([1, 2, 0, 3, 2, 0, 1, 0, 0, 0], [0, 0, 1, 0, 0, 2, 0, 3, 2, 1]),
([0, 0, 3, 3, 3, 1, 0, 1, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0, 3, 0, 3, 3, 1, 1])]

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

end J2fe52fb4224de9985891
namespace J2af35eb2bb2519be3c94
structure State where
  r0 : List Int
def initial : State := ⟨([] : List Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if (decide (x > (0 : Int))) then (if (decide ((Int.ofNat s.r0.length) ≥ (3 : Int))) then (s.r0.tail ++ ([x] : List Int)) else (s.r0 ++ ([x] : List Int))) else s.r0.tail)⟩, (if (decide (x > (0 : Int))) then (0 : Int) else (s.r0.headD 0)))
def invariant (s : State) : Bool := (decide ((Int.ofNat s.r0.length) ≥ (0 : Int)))
def trials : List (List Int × List Int) := [
([0], [0]),
([1, 0], [0, 1]),
([1, 2, 3, 0, 0, 0], [0, 0, 0, 1, 2, 3]),
([3, 2, 1, 3, 1, 2, 0, 0, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0, 3, 1, 2, 0, 0, 0]),
([1, 2, 0, 3, 2, 0, 1, 0, 0, 0], [0, 0, 1, 0, 0, 2, 0, 3, 2, 1]),
([0, 0, 3, 3, 3, 1, 0, 1, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0, 3, 0, 3, 1, 1, 0])]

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

end J2af35eb2bb2519be3c94
namespace J283b791641bc46016db4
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
([0, 0, 3, 3, 3, 1, 0, 1, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0, 1, 0, 1, 3, 3, 3])]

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

end J283b791641bc46016db4
namespace Jd9fd6c589a6e47622999
structure State where
  r0 : List Int
def initial : State := ⟨([] : List Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if (decide (x > (0 : Int))) then (s.r0 ++ ([x] : List Int)) else s.r0.tail)⟩, (if (decide (x > (0 : Int))) then (0 : Int) else (s.r0.headD 0)))
def invariant (s : State) : Bool := (decide ((((Int.ofNat (s.r0.count (1 : Int))) + (Int.ofNat (s.r0.count (2 : Int)))) + (Int.ofNat (s.r0.count (3 : Int)))) = (Int.ofNat s.r0.length)))
def trials : List (List Int × List Int) := [
([0], [0]),
([1, 0], [0, 1]),
([1, 2, 3, 0, 0, 0], [0, 0, 0, 1, 2, 3]),
([3, 2, 1, 3, 1, 2, 0, 0, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0, 3, 2, 1, 3, 1, 2]),
([1, 2, 0, 3, 2, 0, 1, 0, 0, 0], [0, 0, 1, 0, 0, 2, 0, 3, 2, 1]),
([0, 0, 3, 3, 3, 1, 0, 1, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0, 3, 0, 3, 3, 1, 1])]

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

end Jd9fd6c589a6e47622999
namespace Je2f025b131e5e8777165
structure State where
  r0 : Int
  r1 : List Int
def initial : State := ⟨(0 : Int),([] : List Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if ((decide (x = (0 : Int))) && (decide ((Int.ofNat s.r1.length) > (0 : Int)))) then ((s.r0 + (1 : Int)) % (3 : Int)) else s.r0),(if (decide (x > (0 : Int))) then (s.r1 ++ ([x] : List Int)) else (if (decide (s.r0 = (2 : Int))) then s.r1.tail else (s.r1.erase (s.r1.min?.getD 0))))⟩, (if (decide (x > (0 : Int))) then (0 : Int) else (if (decide (s.r0 = (2 : Int))) then (s.r1.headD 0) else (s.r1.min?.getD 0))))
def invariant (s : State) : Bool := (decide ((Int.ofNat s.r1.length) ≥ (0 : Int)))
def trials : List (List Int × List Int) := [
([0], [0]),
([1, 0], [0, 1]),
([1, 2, 3, 0, 0, 0], [0, 0, 0, 1, 2, 3]),
([3, 2, 1, 3, 1, 2, 0, 0, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0, 1, 1, 3, 2, 2, 3]),
([1, 2, 0, 3, 2, 0, 1, 0, 0, 0], [0, 0, 1, 0, 0, 2, 0, 3, 1, 2]),
([0, 0, 3, 3, 3, 1, 0, 1, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0, 1, 0, 1, 3, 3, 3])]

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

end Je2f025b131e5e8777165
namespace J83e32b04162eb993d596
structure State where
  r0 : Int
def initial : State := ⟨(3 : Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if (decide (x = (1 : Int))) then (s.r0 + (1 : Int)) else (if (decide (x = (0 : Int))) then (max (0 : Int) (s.r0 - (1 : Int))) else s.r0))⟩, (if (decide (x = (1 : Int))) then (s.r0 + (1 : Int)) else (if (decide (x = (0 : Int))) then (max (0 : Int) (s.r0 - (1 : Int))) else s.r0)))
def invariant (s : State) : Bool := (decide (s.r0 ≥ (0 : Int)))
def trials : List (List Int × List Int) := [
([4], [3]),
([1, 0, 0], [4, 3, 2]),
([0, 0, 0, 0, 1], [2, 1, 0, 0, 1])]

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

end J83e32b04162eb993d596
namespace J4eac2c7a68fb33e226f9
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
([2, 0, 0, 3, 2, 0, 1, 3, 4, 0, 1], [2, 1, 0, 1, 0, 0, 1, 2, 2, 1, 2])]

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

end J4eac2c7a68fb33e226f9
namespace J858a4a9e6767c50d3c87
structure State where
  r0 : Int
def initial : State := ⟨(3 : Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if (decide (x = (1 : Int))) then (s.r0 + (1 : Int)) else (if (decide (x = (0 : Int))) then (max (0 : Int) (s.r0 - (1 : Int))) else s.r0))⟩, (if (decide (x = (1 : Int))) then (s.r0 + (1 : Int)) else (if (decide (x = (0 : Int))) then (max (0 : Int) (s.r0 - (1 : Int))) else s.r0)))
def invariant (s : State) : Bool := (decide (s.r0 ≥ (0 : Int)))
def trials : List (List Int × List Int) := [
([4], [3]),
([1, 0, 0], [4, 3, 2]),
([0, 0, 0, 0, 1], [2, 1, 0, 0, 1]),
([2, 2, 2, 2, 3, 3, 3, 3, 3], [3, 3, 3, 3, 3, 3, 3, 3, 3]),
([0, 0, 0, 2, 2, 1, 4, 1, 3, 1, 3, 0], [2, 1, 0, 0, 0, 1, 1, 2, 2, 3, 3, 2]),
([2, 0, 0, 3, 2, 0, 1, 3, 4, 0, 1], [3, 2, 1, 1, 1, 0, 1, 1, 1, 0, 1])]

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

end J858a4a9e6767c50d3c87
namespace J476540749b61cb4bf264
structure State where
  r0 : Int
  r1 : Int
def initial : State := ⟨(0 : Int),(3 : Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if ((decide (x = (2 : Int))) && (decide (s.r1 > (0 : Int)))) then (s.r0 + (1 : Int)) else (if ((decide (x = (3 : Int))) && (decide (s.r0 > (0 : Int)))) then (s.r0 - (1 : Int)) else s.r0)),(if ((decide (x = (1 : Int))) || ((decide (x = (3 : Int))) && (decide (s.r0 > (0 : Int))))) then (s.r1 + (1 : Int)) else (if ((decide (x = (0 : Int))) || (decide (x = (2 : Int)))) then (max (0 : Int) (s.r1 - (1 : Int))) else s.r1))⟩, (if ((decide (x = (1 : Int))) || ((decide (x = (3 : Int))) && (decide (s.r0 > (0 : Int))))) then (s.r1 + (1 : Int)) else (if ((decide (x = (0 : Int))) || (decide (x = (2 : Int)))) then (max (0 : Int) (s.r1 - (1 : Int))) else s.r1)))
def invariant (s : State) : Bool := (decide (s.r1 ≥ (0 : Int)))
def trials : List (List Int × List Int) := [
([4], [3]),
([1, 0, 0], [4, 3, 2]),
([0, 0, 0, 0, 1], [2, 1, 0, 0, 1]),
([2, 2, 2, 2, 3, 3, 3, 3, 3], [2, 1, 0, 0, 1, 2, 3, 3, 3]),
([0, 0, 0, 2, 2, 1, 4, 1, 3, 1, 3, 0], [2, 1, 0, 0, 0, 1, 1, 2, 2, 3, 3, 2]),
([2, 0, 0, 3, 2, 0, 1, 3, 4, 0, 1], [2, 1, 0, 1, 0, 0, 1, 2, 2, 1, 2])]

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

end J476540749b61cb4bf264
namespace J4f2573111c6182e98989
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
([4], [3]),
([1, 0, 0], [4, 3, 2]),
([0, 0, 0, 0, 1], [2, 1, 0, 0, 1]),
([2, 2, 2, 2, 3, 3, 3, 3, 3], [2, 1, 0, 0, 0, 0, 1, 2, 3]),
([0, 0, 0, 2, 2, 1, 4, 1, 3, 1, 3, 0], [2, 1, 0, 0, 0, 1, 1, 2, 2, 3, 3, 2]),
([2, 0, 0, 3, 2, 0, 1, 3, 4, 0, 1], [2, 1, 0, 0, 0, 0, 1, 1, 1, 0, 1])]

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

end J4f2573111c6182e98989
namespace J74d8ce67314a56615ec8
structure State where
  r0 : Int
  r1 : Int
  r2 : Int
  r3 : Int
def initial : State := ⟨(0 : Int),(0 : Int),(3 : Int),(0 : Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨s.r3,(if ((decide (x = (2 : Int))) && (decide ((s.r2 + s.r0) > (0 : Int)))) then (s.r1 + (1 : Int)) else (if ((decide (x = (3 : Int))) && (decide (s.r1 > (0 : Int)))) then (s.r1 - (1 : Int)) else s.r1)),(if (decide (x = (1 : Int))) then ((s.r2 + s.r0) + (1 : Int)) else (if ((decide (x = (0 : Int))) || (decide (x = (2 : Int)))) then (max (0 : Int) ((s.r2 + s.r0) - (1 : Int))) else (s.r2 + s.r0))),(if ((decide (x = (3 : Int))) && (decide (s.r1 > (0 : Int)))) then (1 : Int) else (0 : Int))⟩, (if (decide (x = (1 : Int))) then ((s.r2 + s.r0) + (1 : Int)) else (if ((decide (x = (0 : Int))) || (decide (x = (2 : Int)))) then (max (0 : Int) ((s.r2 + s.r0) - (1 : Int))) else (s.r2 + s.r0))))
def invariant (s : State) : Bool := ((decide (s.r2 ≥ (0 : Int))) && (decide (s.r1 ≥ (0 : Int))) && ((decide (s.r3 = (0 : Int))) || (decide (s.r3 = (1 : Int)))) && ((decide (s.r0 = (0 : Int))) || (decide (s.r0 = (1 : Int)))))
def trials : List (List Int × List Int) := [
([4], [3]),
([1, 0, 0], [4, 3, 2]),
([0, 0, 0, 0, 1], [2, 1, 0, 0, 1]),
([2, 2, 2, 2, 3, 3, 3, 3, 3], [2, 1, 0, 0, 0, 0, 1, 2, 3]),
([0, 0, 0, 2, 2, 1, 4, 1, 3, 1, 3, 0], [2, 1, 0, 0, 0, 1, 1, 2, 2, 3, 3, 2]),
([2, 0, 0, 3, 2, 0, 1, 3, 4, 0, 1], [2, 1, 0, 0, 0, 0, 1, 1, 1, 0, 1])]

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

end J74d8ce67314a56615ec8
namespace J49414a8703421a596e0b
structure State where
  r0 : Int
  r1 : Int
  r2 : Int
  r3 : Int
def initial : State := ⟨(0 : Int),(0 : Int),(0 : Int),(3 : Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨s.r2,(if ((decide (x = (2 : Int))) && (decide ((s.r3 + s.r0) > (0 : Int)))) then (s.r1 + (1 : Int)) else (if ((decide (x = (3 : Int))) && (decide (s.r1 > (0 : Int)))) then (s.r1 - (1 : Int)) else s.r1)),(if ((decide (x = (3 : Int))) && (decide (s.r1 > (0 : Int)))) then (1 : Int) else (0 : Int)),(if (decide (x = (1 : Int))) then ((s.r3 + s.r0) + (1 : Int)) else (if ((decide (x = (0 : Int))) || (decide (x = (2 : Int)))) then (max (0 : Int) ((s.r3 + s.r0) - (1 : Int))) else (s.r3 + s.r0)))⟩, (if (decide (x = (1 : Int))) then ((s.r3 + s.r0) + (1 : Int)) else (if ((decide (x = (0 : Int))) || (decide (x = (2 : Int)))) then (max (0 : Int) ((s.r3 + s.r0) - (1 : Int))) else (s.r3 + s.r0))))
def invariant (s : State) : Bool := (decide (s.r3 ≥ (0 : Int)))
def trials : List (List Int × List Int) := [
([4], [3]),
([1, 0, 0], [4, 3, 2]),
([0, 0, 0, 0, 1], [2, 1, 0, 0, 1]),
([2, 2, 2, 2, 3, 3, 3, 3, 3], [2, 1, 0, 0, 0, 0, 1, 2, 3]),
([0, 0, 0, 2, 2, 1, 4, 1, 3, 1, 3, 0], [2, 1, 0, 0, 0, 1, 1, 2, 2, 3, 3, 2]),
([2, 0, 0, 3, 2, 0, 1, 3, 4, 0, 1], [2, 1, 0, 0, 0, 0, 1, 1, 1, 0, 1])]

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

end J49414a8703421a596e0b
namespace J14f3c542d53469d52a09
structure State where
  r0 : Int
  r1 : Int
def initial : State := ⟨(0 : Int),(3 : Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if ((decide (x = (2 : Int))) && (decide (s.r1 > (0 : Int)))) then (s.r0 + (1 : Int)) else (if (decide (x = (3 : Int))) then (max (0 : Int) (s.r0 - (2 : Int))) else s.r0)),(if (decide (x = (1 : Int))) then (s.r1 + (1 : Int)) else (if ((decide (x = (0 : Int))) || (decide (x = (2 : Int)))) then (max (0 : Int) (s.r1 - (1 : Int))) else (if (decide (x = (3 : Int))) then (s.r1 + (min (2 : Int) s.r0)) else s.r1)))⟩, (if (decide (x = (1 : Int))) then (s.r1 + (1 : Int)) else (if ((decide (x = (0 : Int))) || (decide (x = (2 : Int)))) then (max (0 : Int) (s.r1 - (1 : Int))) else (if (decide (x = (3 : Int))) then (s.r1 + (min (2 : Int) s.r0)) else s.r1))))
def invariant (s : State) : Bool := ((decide (s.r1 ≥ (0 : Int))) && (decide (s.r0 ≥ (0 : Int))))
def trials : List (List Int × List Int) := [
([4], [3]),
([1, 0, 0], [4, 3, 2]),
([0, 0, 0, 0, 1], [2, 1, 0, 0, 1]),
([2, 2, 2, 2, 3, 3, 3, 3, 3], [2, 1, 0, 0, 2, 3, 3, 3, 3]),
([0, 0, 0, 2, 2, 1, 4, 1, 3, 1, 3, 0], [2, 1, 0, 0, 0, 1, 1, 2, 2, 3, 3, 2]),
([2, 0, 0, 3, 2, 0, 1, 3, 4, 0, 1], [2, 1, 0, 1, 0, 0, 1, 2, 2, 1, 2])]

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

end J14f3c542d53469d52a09
namespace J1e43af0f0e781b5c88b4
structure State where
  r0 : Int
  r1 : Int
def initial : State := ⟨(0 : Int),(3 : Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if ((decide (x = (2 : Int))) && (decide (s.r1 > (0 : Int)))) then (s.r0 + (1 : Int)) else (if (decide (x = (3 : Int))) then (max (0 : Int) (s.r0 - (2 : Int))) else s.r0)),(if (decide (x = (1 : Int))) then (s.r1 + (1 : Int)) else (if ((decide (x = (0 : Int))) || (decide (x = (2 : Int)))) then (max (0 : Int) (s.r1 - (1 : Int))) else (if (decide (x = (3 : Int))) then (s.r1 + (min (2 : Int) s.r0)) else s.r1)))⟩, (if (decide (x = (1 : Int))) then (s.r1 + (1 : Int)) else (if ((decide (x = (0 : Int))) || (decide (x = (2 : Int)))) then (max (0 : Int) (s.r1 - (1 : Int))) else (if (decide (x = (3 : Int))) then (s.r1 + (min (2 : Int) s.r0)) else s.r1))))
def invariant (s : State) : Bool := (decide (s.r1 ≥ (0 : Int)))
def trials : List (List Int × List Int) := [
([4], [3]),
([1, 0, 0], [4, 3, 2]),
([0, 0, 0, 0, 1], [2, 1, 0, 0, 1]),
([2, 2, 2, 2, 3, 3, 3, 3, 3], [2, 1, 0, 0, 2, 3, 3, 3, 3]),
([0, 0, 0, 2, 2, 1, 4, 1, 3, 1, 3, 0], [2, 1, 0, 0, 0, 1, 1, 2, 2, 3, 3, 2]),
([2, 0, 0, 3, 2, 0, 1, 3, 4, 0, 1], [2, 1, 0, 1, 0, 0, 1, 2, 2, 1, 2])]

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

end J1e43af0f0e781b5c88b4
namespace J73b9d0300be9aeb567c4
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
([0, 0, 3, 0, 2, 1, 3, 0, 0, 0, 0, 1], [0, 0, 0, 3, 0, 0, 0, 1, 2, 3, 0, 0])]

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

end J73b9d0300be9aeb567c4
namespace Je72b02bfa639fb6205d7
structure State where
  r0 : List Int
def initial : State := ⟨([] : List Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if (decide (x > (0 : Int))) then (s.r0 ++ ([x] : List Int)) else s.r0.tail)⟩, (if (decide (x > (0 : Int))) then (0 : Int) else (s.r0.headD 0)))
def invariant (s : State) : Bool := (decide ((Int.ofNat s.r0.length) = (((Int.ofNat (s.r0.count (1 : Int))) + (Int.ofNat (s.r0.count (2 : Int)))) + (Int.ofNat (s.r0.count (3 : Int))))))
def trials : List (List Int × List Int) := [
([0], [0]),
([1, 0], [0, 1]),
([1, 2, 3, 0, 0, 0], [0, 0, 0, 1, 2, 3]),
([3, 2, 1, 1, 3, 2, 3, 2, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0, 0, 0, 3, 2, 1, 1]),
([3, 3, 2, 1, 2, 1, 0, 0, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0, 3, 3, 2, 1, 2, 1]),
([0, 0, 3, 0, 2, 1, 3, 0, 0, 0, 0, 1], [0, 0, 0, 3, 0, 0, 0, 2, 1, 3, 0, 0])]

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

end Je72b02bfa639fb6205d7
namespace Jfb46849e12f20274577d
structure State where
  r0 : List Int
def initial : State := ⟨([] : List Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if (decide (x > (0 : Int))) then (s.r0 ++ ([x] : List Int)) else (s.r0.erase (s.r0.min?.getD 0)))⟩, (if (decide (x > (0 : Int))) then (0 : Int) else (s.r0.min?.getD 0)))
def invariant (s : State) : Bool := (decide ((Int.ofNat s.r0.length) ≥ (0 : Int)))
def trials : List (List Int × List Int) := [
([0], [0]),
([1, 0], [0, 1]),
([1, 2, 3, 0, 0, 0], [0, 0, 0, 1, 2, 3]),
([3, 2, 1, 1, 3, 2, 3, 2, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 2, 2]),
([3, 3, 2, 1, 2, 1, 0, 0, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0, 1, 1, 2, 2, 3, 3]),
([0, 0, 3, 0, 2, 1, 3, 0, 0, 0, 0, 1], [0, 0, 0, 3, 0, 0, 0, 1, 2, 3, 0, 0])]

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

end Jfb46849e12f20274577d
namespace Jfc82fc3c775c9859b593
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
([0, 0, 3, 0, 2, 1, 3, 0, 0, 0, 0, 1], [0, 0, 0, 3, 0, 0, 0, 2, 1, 3, 0, 0])]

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

end Jfc82fc3c775c9859b593
namespace Jf6641b60de26f5763f34
structure State where
  r0 : List Int
def initial : State := ⟨([] : List Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if (decide (x > (0 : Int))) then (s.r0 ++ ([x] : List Int)) else s.r0.tail)⟩, (if (decide (x > (0 : Int))) then (0 : Int) else (s.r0.headD 0)))
def invariant (s : State) : Bool := (decide ((Int.ofNat s.r0.length) ≤ (3 : Int)))
def trials : List (List Int × List Int) := [
([0], [0]),
([1, 0], [0, 1]),
([1, 2, 3, 0, 0, 0], [0, 0, 0, 1, 2, 3]),
([3, 2, 1, 1, 3, 2, 3, 2, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0, 0, 0, 3, 2, 1, 1]),
([3, 3, 2, 1, 2, 1, 0, 0, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0, 3, 3, 2, 1, 2, 1]),
([0, 0, 3, 0, 2, 1, 3, 0, 0, 0, 0, 1], [0, 0, 0, 3, 0, 0, 0, 2, 1, 3, 0, 0])]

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

end Jf6641b60de26f5763f34
namespace Ja837d4f0ed703e2ef3da
structure State where
  r0 : List Int
def initial : State := ⟨([] : List Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if (decide (x > (0 : Int))) then ((if (decide ((Int.ofNat s.r0.length) ≥ (3 : Int))) then s.r0.tail else s.r0) ++ ([x] : List Int)) else s.r0.tail)⟩, (if (decide (x > (0 : Int))) then (0 : Int) else (s.r0.headD 0)))
def invariant (s : State) : Bool := (decide ((Int.ofNat s.r0.length) ≥ (0 : Int)))
def trials : List (List Int × List Int) := [
([0], [0]),
([1, 0], [0, 1]),
([1, 2, 3, 0, 0, 0], [0, 0, 0, 1, 2, 3]),
([3, 2, 1, 1, 3, 2, 3, 2, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0, 0, 0, 2, 3, 2, 0]),
([3, 3, 2, 1, 2, 1, 0, 0, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0, 1, 2, 1, 0, 0, 0]),
([0, 0, 3, 0, 2, 1, 3, 0, 0, 0, 0, 1], [0, 0, 0, 3, 0, 0, 0, 2, 1, 3, 0, 0])]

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

end Ja837d4f0ed703e2ef3da
namespace J356ae513649cbd3f2c5f
structure State where
  r0 : Int
  r1 : List Int
def initial : State := ⟨(0 : Int),([] : List Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if (decide (x > (0 : Int))) then s.r0 else ((s.r0 + (1 : Int)) % (3 : Int))),(if (decide (x > (0 : Int))) then (s.r1 ++ ([x] : List Int)) else (if (decide (s.r0 = (2 : Int))) then s.r1.tail else (s.r1.erase (s.r1.min?.getD 0))))⟩, (if (decide (x > (0 : Int))) then (0 : Int) else (if (decide (s.r0 = (2 : Int))) then (s.r1.headD 0) else (s.r1.min?.getD 0))))
def invariant (s : State) : Bool := ((decide (s.r0 ≥ (0 : Int))) && (decide (s.r0 < (3 : Int))))
def trials : List (List Int × List Int) := [
([0], [0]),
([1, 0], [0, 1]),
([1, 2, 3, 0, 0, 0], [0, 0, 0, 1, 2, 3]),
([3, 2, 1, 1, 3, 2, 3, 2, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 3, 2]),
([3, 3, 2, 1, 2, 1, 0, 0, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0, 1, 1, 3, 2, 2, 3]),
([0, 0, 3, 0, 2, 1, 3, 0, 0, 0, 0, 1], [0, 0, 0, 3, 0, 0, 0, 1, 2, 3, 0, 0])]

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

end J356ae513649cbd3f2c5f
namespace J8ab1cf33e1e148981f36
structure State where
  r0 : Int
  r1 : List Int
def initial : State := ⟨(0 : Int),([] : List Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if (decide (x > (0 : Int))) then s.r0 else (if (decide ((Int.ofNat s.r1.length) ≤ (1 : Int))) then (0 : Int) else ((s.r0 + (1 : Int)) % (3 : Int)))),(if (decide (x > (0 : Int))) then (s.r1 ++ ([x] : List Int)) else (if (decide (s.r0 = (2 : Int))) then s.r1.tail else (s.r1.erase (s.r1.min?.getD 0))))⟩, (if (decide (x > (0 : Int))) then (0 : Int) else (if (decide (s.r0 = (2 : Int))) then (s.r1.headD 0) else (s.r1.min?.getD 0))))
def invariant (s : State) : Bool := ((decide (s.r0 ≥ (0 : Int))) && (decide (s.r0 < (3 : Int))) && ((decide ((Int.ofNat s.r1.length) ≠ (0 : Int))) || (decide (s.r0 = (0 : Int)))))
def trials : List (List Int × List Int) := [
([0], [0]),
([1, 0], [0, 1]),
([1, 2, 3, 0, 0, 0], [0, 0, 0, 1, 2, 3]),
([3, 2, 1, 1, 3, 2, 3, 2, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 3, 2]),
([3, 3, 2, 1, 2, 1, 0, 0, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0, 1, 1, 3, 2, 2, 3]),
([0, 0, 3, 0, 2, 1, 3, 0, 0, 0, 0, 1], [0, 0, 0, 3, 0, 0, 0, 1, 2, 3, 0, 0])]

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

end J8ab1cf33e1e148981f36
namespace J302cc4a69f57d66800aa
structure State where
  r0 : Int
  r1 : List Int
def initial : State := ⟨(0 : Int),([] : List Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if (decide (x > (0 : Int))) then s.r0 else ((s.r0 + (1 : Int)) % (3 : Int))),(if (decide (x > (0 : Int))) then (s.r1 ++ ([x] : List Int)) else (if (decide (s.r0 = (2 : Int))) then s.r1.tail else (s.r1.erase (s.r1.min?.getD 0))))⟩, (if (decide (x > (0 : Int))) then (0 : Int) else (if (decide (s.r0 = (2 : Int))) then (s.r1.headD 0) else (s.r1.min?.getD 0))))
def invariant (s : State) : Bool := (decide ((Int.ofNat s.r1.length) ≥ (0 : Int)))
def trials : List (List Int × List Int) := [
([0], [0]),
([1, 0], [0, 1]),
([1, 2, 3, 0, 0, 0], [0, 0, 0, 1, 2, 3]),
([3, 2, 1, 1, 3, 2, 3, 2, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 3, 2]),
([3, 3, 2, 1, 2, 1, 0, 0, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0, 1, 1, 3, 2, 2, 3]),
([0, 0, 3, 0, 2, 1, 3, 0, 0, 0, 0, 1], [0, 0, 0, 3, 0, 0, 0, 1, 2, 3, 0, 0])]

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

end J302cc4a69f57d66800aa
namespace J5fd6b21a2cad467b7ade
structure State where
  r0 : Int
  r1 : Int
def initial : State := ⟨(0 : Int),(3 : Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if ((decide (x = (2 : Int))) && (decide (s.r1 > (0 : Int)))) then (s.r0 + (1 : Int)) else (if ((decide (x = (3 : Int))) && (decide (s.r0 > (0 : Int)))) then (s.r0 - (1 : Int)) else s.r0)),(if ((decide (x = (1 : Int))) || ((decide (x = (3 : Int))) && (decide (s.r0 > (0 : Int))))) then (s.r1 + (1 : Int)) else (if (((decide (x = (0 : Int))) || (decide (x = (2 : Int)))) && (decide (s.r1 > (0 : Int)))) then (s.r1 - (1 : Int)) else s.r1))⟩, (if ((decide (x = (1 : Int))) || ((decide (x = (3 : Int))) && (decide (s.r0 > (0 : Int))))) then (s.r1 + (1 : Int)) else (if (((decide (x = (0 : Int))) || (decide (x = (2 : Int)))) && (decide (s.r1 > (0 : Int)))) then (s.r1 - (1 : Int)) else s.r1)))
def invariant (s : State) : Bool := ((decide (s.r1 ≥ (0 : Int))) && (decide (s.r0 ≥ (0 : Int))))
def trials : List (List Int × List Int) := [
([4], [3]),
([1, 0, 0], [4, 3, 2]),
([0, 0, 0, 0, 1], [2, 1, 0, 0, 1])]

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

end J5fd6b21a2cad467b7ade
namespace Jf7382ae5710309f24406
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
([2, 2, 0, 0, 0, 1, 3, 1, 0, 4], [2, 1, 0, 0, 0, 1, 2, 3, 2, 2])]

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

end Jf7382ae5710309f24406
namespace J1588817ebeb71ac31d0f
structure State where
  r0 : Int
  r1 : Int
def initial : State := ⟨(3 : Int),(0 : Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if ((decide (x = (1 : Int))) || ((decide (x = (3 : Int))) && (decide (s.r1 > (0 : Int))))) then (s.r0 + (1 : Int)) else (if ((decide (x = (0 : Int))) || (decide (x = (2 : Int)))) then (max (0 : Int) (s.r0 - (1 : Int))) else s.r0)),(if ((decide (x = (2 : Int))) && (decide (s.r0 > (0 : Int)))) then (s.r1 + (1 : Int)) else (if ((decide (x = (3 : Int))) && (decide (s.r1 > (0 : Int)))) then (s.r1 - (1 : Int)) else s.r1))⟩, (if ((decide (x = (1 : Int))) || ((decide (x = (3 : Int))) && (decide (s.r1 > (0 : Int))))) then (s.r0 + (1 : Int)) else (if ((decide (x = (0 : Int))) || (decide (x = (2 : Int)))) then (max (0 : Int) (s.r0 - (1 : Int))) else s.r0)))
def invariant (s : State) : Bool := ((decide (s.r0 ≥ (0 : Int))) && (decide (s.r1 ≥ (0 : Int))))
def trials : List (List Int × List Int) := [
([4], [3]),
([1, 0, 0], [4, 3, 2]),
([0, 0, 0, 0, 1], [2, 1, 0, 0, 1]),
([2, 2, 2, 2, 2, 3, 3, 3], [2, 1, 0, 0, 0, 1, 2, 3]),
([0, 0, 0, 2, 2, 1, 1, 1, 1], [2, 1, 0, 0, 0, 1, 2, 3, 4]),
([2, 2, 0, 0, 0, 1, 3, 1, 0, 4], [2, 1, 0, 0, 0, 1, 2, 3, 2, 2])]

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

end J1588817ebeb71ac31d0f
namespace J218567358f3b5f5813fd
structure State where
  r0 : Int
def initial : State := ⟨(3 : Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if (decide (x = (1 : Int))) then (s.r0 + (1 : Int)) else (if (decide (x = (0 : Int))) then (max (0 : Int) (s.r0 - (1 : Int))) else s.r0))⟩, (if (decide (x = (1 : Int))) then (s.r0 + (1 : Int)) else (if (decide (x = (0 : Int))) then (max (0 : Int) (s.r0 - (1 : Int))) else s.r0)))
def invariant (s : State) : Bool := (decide (s.r0 ≥ (0 : Int)))
def trials : List (List Int × List Int) := [
([4], [3]),
([1, 0, 0], [4, 3, 2]),
([0, 0, 0, 0, 1], [2, 1, 0, 0, 1]),
([2, 2, 2, 2, 2, 3, 3, 3], [3, 3, 3, 3, 3, 3, 3, 3]),
([0, 0, 0, 2, 2, 1, 1, 1, 1], [2, 1, 0, 0, 0, 1, 2, 3, 4]),
([2, 2, 0, 0, 0, 1, 3, 1, 0, 4], [3, 3, 2, 1, 0, 1, 1, 2, 1, 1])]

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

end J218567358f3b5f5813fd
namespace Ja01964440ecf51a68dd9
structure State where
  r0 : Int
  r1 : Int
def initial : State := ⟨(0 : Int),(3 : Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if ((decide (x = (2 : Int))) && (decide (s.r1 > (0 : Int)))) then (s.r0 + (1 : Int)) else (if ((decide (x = (3 : Int))) && (decide (s.r0 > (0 : Int)))) then (s.r0 - (1 : Int)) else s.r0)),(if ((decide (x = (1 : Int))) || ((decide (x = (3 : Int))) && (decide (s.r0 > (0 : Int))))) then (s.r1 + (1 : Int)) else (if ((decide (x = (0 : Int))) || (decide (x = (2 : Int)))) then (max (0 : Int) (s.r1 - (1 : Int))) else s.r1))⟩, (if ((decide (x = (1 : Int))) || ((decide (x = (3 : Int))) && (decide (s.r0 > (0 : Int))))) then (s.r1 + (1 : Int)) else (if ((decide (x = (0 : Int))) || (decide (x = (2 : Int)))) then (max (0 : Int) (s.r1 - (1 : Int))) else s.r1)))
def invariant (s : State) : Bool := (decide (s.r1 ≥ (0 : Int)))
def trials : List (List Int × List Int) := [
([4], [3]),
([1, 0, 0], [4, 3, 2]),
([0, 0, 0, 0, 1], [2, 1, 0, 0, 1]),
([2, 2, 2, 2, 2, 3, 3, 3], [2, 1, 0, 0, 0, 1, 2, 3]),
([0, 0, 0, 2, 2, 1, 1, 1, 1], [2, 1, 0, 0, 0, 1, 2, 3, 4]),
([2, 2, 0, 0, 0, 1, 3, 1, 0, 4], [2, 1, 0, 0, 0, 1, 2, 3, 2, 2])]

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

end Ja01964440ecf51a68dd9
namespace Jf4c05134363d9e041a7b
structure State where
  r0 : Int
  r1 : List Int
def initial : State := ⟨(3 : Int),([] : List Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if ((decide (x = (1 : Int))) || ((decide (x = (3 : Int))) && (decide ((s.r1.headD 0) = (1 : Int))))) then (s.r0 + (1 : Int)) else (if ((decide (s.r0 > (0 : Int))) && ((decide (x = (2 : Int))) || ((decide (x = (0 : Int))) && (!(s.r1.contains (0 : Int)))))) then (s.r0 - (1 : Int)) else s.r0)),(if (decide (x = (2 : Int))) then ((if (decide (s.r0 > (0 : Int))) then ([(1 : Int)] : List Int) else ([(0 : Int)] : List Int)) ++ s.r1) else (if ((decide (x = (0 : Int))) && (decide (s.r0 = (0 : Int)))) then (([(0 : Int)] : List Int) ++ s.r1) else (if (decide (x = (0 : Int))) then (s.r1.erase (0 : Int)) else (if (decide (x = (3 : Int))) then s.r1.tail else s.r1))))⟩, (if ((decide (x = (1 : Int))) || ((decide (x = (3 : Int))) && (decide ((s.r1.headD 0) = (1 : Int))))) then (s.r0 + (1 : Int)) else (if ((decide (s.r0 > (0 : Int))) && ((decide (x = (2 : Int))) || ((decide (x = (0 : Int))) && (!(s.r1.contains (0 : Int)))))) then (s.r0 - (1 : Int)) else s.r0)))
def invariant (s : State) : Bool := ((decide (s.r0 ≥ (0 : Int))) && (decide (((Int.ofNat (s.r1.count (0 : Int))) + (Int.ofNat (s.r1.count (1 : Int)))) = (Int.ofNat s.r1.length))))
def trials : List (List Int × List Int) := [
([4], [3]),
([1, 0, 0], [4, 3, 2]),
([0, 0, 0, 0, 1], [2, 1, 0, 0, 1]),
([2, 2, 2, 2, 2, 3, 3, 3], [2, 1, 0, 0, 0, 0, 0, 1]),
([0, 0, 0, 2, 2, 1, 1, 1, 1], [2, 1, 0, 0, 0, 1, 2, 3, 4]),
([2, 2, 0, 0, 0, 1, 3, 1, 0, 4], [2, 1, 0, 0, 0, 1, 1, 2, 2, 2])]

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

end Jf4c05134363d9e041a7b
namespace J46ec1d5fae70b22cd9e8
structure State where
  r0 : Int
  r1 : List Int
def initial : State := ⟨(3 : Int),([] : List Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if ((decide (x = (1 : Int))) || ((decide (x = (3 : Int))) && (decide ((s.r1.headD 0) = (1 : Int))))) then (s.r0 + (1 : Int)) else (if ((decide (s.r0 > (0 : Int))) && ((decide (x = (2 : Int))) || ((decide (x = (0 : Int))) && (!(s.r1.contains (2 : Int)))))) then (s.r0 - (1 : Int)) else s.r0)),(if (decide (x = (2 : Int))) then ((if (decide (s.r0 > (0 : Int))) then ([(1 : Int)] : List Int) else ([(0 : Int)] : List Int)) ++ s.r1) else (if (decide (x = (3 : Int))) then s.r1.tail else (if ((decide (x = (0 : Int))) && (decide (s.r0 = (0 : Int))) && (s.r1.contains (1 : Int))) then (([(2 : Int)] : List Int) ++ (s.r1.erase (1 : Int))) else (if ((decide (x = (0 : Int))) && (decide (s.r0 > (0 : Int)))) then (s.r1.erase (2 : Int)) else s.r1))))⟩, (if ((decide (x = (1 : Int))) || ((decide (x = (3 : Int))) && (decide ((s.r1.headD 0) = (1 : Int))))) then (s.r0 + (1 : Int)) else (if ((decide (s.r0 > (0 : Int))) && ((decide (x = (2 : Int))) || ((decide (x = (0 : Int))) && (!(s.r1.contains (2 : Int)))))) then (s.r0 - (1 : Int)) else s.r0)))
def invariant (s : State) : Bool := ((decide (s.r0 ≥ (0 : Int))) && (decide ((Int.ofNat s.r1.length) = (((Int.ofNat (s.r1.count (0 : Int))) + (Int.ofNat (s.r1.count (1 : Int)))) + (Int.ofNat (s.r1.count (2 : Int)))))))
def trials : List (List Int × List Int) := [
([4], [3]),
([1, 0, 0], [4, 3, 2]),
([0, 0, 0, 0, 1], [2, 1, 0, 0, 1]),
([2, 2, 2, 2, 2, 3, 3, 3], [2, 1, 0, 0, 0, 0, 0, 1]),
([0, 0, 0, 2, 2, 1, 1, 1, 1], [2, 1, 0, 0, 0, 1, 2, 3, 4]),
([2, 2, 0, 0, 0, 1, 3, 1, 0, 4], [2, 1, 0, 0, 0, 1, 1, 2, 2, 2])]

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

end J46ec1d5fae70b22cd9e8
namespace Jb9ae98f21dab9282225d
structure State where
  r0 : Int
  r1 : List Int
def initial : State := ⟨(3 : Int),([] : List Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if ((decide (x = (1 : Int))) || ((decide (x = (3 : Int))) && (decide ((s.r1.headD 0) = (1 : Int))))) then (s.r0 + (1 : Int)) else (if ((decide (s.r0 > (0 : Int))) && ((decide (x = (2 : Int))) || ((decide (x = (0 : Int))) && ((decide ((Int.ofNat s.r1.length) = (0 : Int))) || (decide ((s.r1.headD 0) = (1 : Int))))))) then (s.r0 - (1 : Int)) else s.r0)),(if (decide (x = (2 : Int))) then (([(if (decide (s.r0 > (0 : Int))) then (1 : Int) else (0 : Int))] : List Int) ++ s.r1) else (if ((decide (x = (3 : Int))) || ((decide (x = (0 : Int))) && (decide (s.r0 > (0 : Int))) && (decide ((s.r1.headD 0) = (0 : Int))))) then s.r1.tail else (if ((decide (x = (0 : Int))) && (decide (s.r0 = (0 : Int))) && (decide ((Int.ofNat s.r1.length) > (0 : Int)))) then (([(0 : Int)] : List Int) ++ s.r1) else s.r1)))⟩, (if ((decide (x = (1 : Int))) || ((decide (x = (3 : Int))) && (decide ((s.r1.headD 0) = (1 : Int))))) then (s.r0 + (1 : Int)) else (if ((decide (s.r0 > (0 : Int))) && ((decide (x = (2 : Int))) || ((decide (x = (0 : Int))) && ((decide ((Int.ofNat s.r1.length) = (0 : Int))) || (decide ((s.r1.headD 0) = (1 : Int))))))) then (s.r0 - (1 : Int)) else s.r0)))
def invariant (s : State) : Bool := (decide (s.r0 ≥ (0 : Int)))
def trials : List (List Int × List Int) := [
([4], [3]),
([1, 0, 0], [4, 3, 2]),
([0, 0, 0, 0, 1], [2, 1, 0, 0, 1]),
([2, 2, 2, 2, 2, 3, 3, 3], [2, 1, 0, 0, 0, 0, 0, 1]),
([0, 0, 0, 2, 2, 1, 1, 1, 1], [2, 1, 0, 0, 0, 1, 2, 3, 4]),
([2, 2, 0, 0, 0, 1, 3, 1, 0, 4], [2, 1, 0, 0, 0, 1, 1, 2, 2, 2])]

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

end Jb9ae98f21dab9282225d
namespace J97e08696daa44629bd0c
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
([2, 2, 0, 0, 0, 1, 3, 1, 0, 4], [2, 1, 0, 0, 0, 1, 1, 2, 1, 1])]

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

end J97e08696daa44629bd0c
namespace J6dfc8683e35e0e5529c2
structure State where
  r0 : Int
  r1 : Int
def initial : State := ⟨(0 : Int),(3 : Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if ((decide (x = (2 : Int))) && (decide (s.r1 > (0 : Int)))) then (s.r0 + (1 : Int)) else (if ((decide (x = (0 : Int))) && (decide (s.r1 = (0 : Int))) && (decide (s.r0 > (0 : Int)))) then (s.r0 - (1 : Int)) else (if (decide (x = (3 : Int))) then (max (0 : Int) (s.r0 - (2 : Int))) else s.r0))),(if (decide (x = (1 : Int))) then (s.r1 + (1 : Int)) else (if ((decide (x = (0 : Int))) || (decide (x = (2 : Int)))) then (max (0 : Int) (s.r1 - (1 : Int))) else (if (decide (x = (3 : Int))) then (s.r1 + (min (2 : Int) s.r0)) else s.r1)))⟩, (if (decide (x = (1 : Int))) then (s.r1 + (1 : Int)) else (if ((decide (x = (0 : Int))) || (decide (x = (2 : Int)))) then (max (0 : Int) (s.r1 - (1 : Int))) else (if (decide (x = (3 : Int))) then (s.r1 + (min (2 : Int) s.r0)) else s.r1))))
def invariant (s : State) : Bool := ((decide (s.r1 ≥ (0 : Int))) && (decide (s.r0 ≥ (0 : Int))))
def trials : List (List Int × List Int) := [
([4], [3]),
([1, 0, 0], [4, 3, 2]),
([0, 0, 0, 0, 1], [2, 1, 0, 0, 1]),
([2, 2, 2, 2, 2, 3, 3, 3], [2, 1, 0, 0, 0, 2, 3, 3]),
([0, 0, 0, 2, 2, 1, 1, 1, 1], [2, 1, 0, 0, 0, 1, 2, 3, 4]),
([2, 2, 0, 0, 0, 1, 3, 1, 0, 4], [2, 1, 0, 0, 0, 1, 1, 2, 1, 1])]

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

end J6dfc8683e35e0e5529c2
namespace Jdc8c6b4c5163a6f3fc8e
structure State where
  r0 : Int
  r1 : Int
def initial : State := ⟨(0 : Int),(3 : Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if ((decide (x = (2 : Int))) && (decide (s.r1 > (0 : Int)))) then (s.r0 + (1 : Int)) else (if ((decide (x = (0 : Int))) && (decide (s.r1 = (0 : Int)))) then (max (0 : Int) (s.r0 - (1 : Int))) else (if (decide (x = (3 : Int))) then (max (0 : Int) (s.r0 - (2 : Int))) else s.r0))),(if (decide (x = (1 : Int))) then (s.r1 + (1 : Int)) else (if ((decide (x = (0 : Int))) || (decide (x = (2 : Int)))) then (max (0 : Int) (s.r1 - (1 : Int))) else (if (decide (x = (3 : Int))) then (s.r1 + (min (2 : Int) s.r0)) else s.r1)))⟩, (if (decide (x = (1 : Int))) then (s.r1 + (1 : Int)) else (if ((decide (x = (0 : Int))) || (decide (x = (2 : Int)))) then (max (0 : Int) (s.r1 - (1 : Int))) else (if (decide (x = (3 : Int))) then (s.r1 + (min (2 : Int) s.r0)) else s.r1))))
def invariant (s : State) : Bool := (decide (s.r1 ≥ (0 : Int)))
def trials : List (List Int × List Int) := [
([4], [3]),
([1, 0, 0], [4, 3, 2]),
([0, 0, 0, 0, 1], [2, 1, 0, 0, 1]),
([2, 2, 2, 2, 2, 3, 3, 3], [2, 1, 0, 0, 0, 2, 3, 3]),
([0, 0, 0, 2, 2, 1, 1, 1, 1], [2, 1, 0, 0, 0, 1, 2, 3, 4]),
([2, 2, 0, 0, 0, 1, 3, 1, 0, 4], [2, 1, 0, 0, 0, 1, 1, 2, 1, 1])]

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

end Jdc8c6b4c5163a6f3fc8e
namespace J190a4c16852394082a08
structure State where
  r0 : List Int
def initial : State := ⟨([] : List Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if (decide (x > (0 : Int))) then (s.r0 ++ ([x] : List Int)) else s.r0.tail)⟩, (if (decide (x > (0 : Int))) then (0 : Int) else (s.r0.headD 0)))
def invariant (s : State) : Bool := ((decide ((Int.ofNat s.r0.length) = (0 : Int))) || ((decide ((s.r0.min?.getD 0) ≥ (1 : Int))) && (decide ((s.r0.min?.getD 0) ≤ (3 : Int)))))
def trials : List (List Int × List Int) := [
([0], [0]),
([1, 0], [0, 1]),
([1, 2, 3, 0, 0, 0], [0, 0, 0, 1, 2, 3])]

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

end J190a4c16852394082a08
namespace Ja112b66dd7f5ed0058bf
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
([1, 2, 3, 3, 3, 3, 3, 3, 3, 3, 0, 0], [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 2])]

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

end Ja112b66dd7f5ed0058bf
namespace Jdc447b58e3bf9d879575
structure State where
  r0 : List Int
def initial : State := ⟨([] : List Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if ((decide (x > (0 : Int))) && (decide ((Int.ofNat s.r0.length) < (2 : Int)))) then (s.r0 ++ ([x] : List Int)) else (if (decide (x > (0 : Int))) then s.r0 else s.r0.tail))⟩, (if (decide (x > (0 : Int))) then (0 : Int) else (s.r0.headD 0)))
def invariant (s : State) : Bool := (decide ((Int.ofNat s.r0.length) ≤ (2 : Int)))
def trials : List (List Int × List Int) := [
([0], [0]),
([1, 0], [0, 1]),
([1, 2, 3, 0, 0, 0], [0, 0, 0, 1, 2, 0]),
([1, 2, 0], [0, 0, 1]),
([1, 2, 0, 3, 0], [0, 0, 1, 0, 2]),
([1, 2, 3, 3, 3, 3, 3, 3, 3, 3, 0, 0], [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 2])]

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

end Jdc447b58e3bf9d879575
namespace J3d41d298315ee47481c7
structure State where
  r0 : List Int
def initial : State := ⟨([] : List Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if (decide (x > (0 : Int))) then (s.r0 ++ ([x] : List Int)) else s.r0.tail)⟩, (if (decide (x > (0 : Int))) then (0 : Int) else (s.r0.headD 0)))
def invariant (s : State) : Bool := (decide ((Int.ofNat (s.r0.count (0 : Int))) = (0 : Int)))
def trials : List (List Int × List Int) := [
([0], [0]),
([1, 0], [0, 1]),
([1, 2, 3, 0, 0, 0], [0, 0, 0, 1, 2, 3]),
([1, 2, 0], [0, 0, 1]),
([1, 2, 0, 3, 0], [0, 0, 1, 0, 2]),
([1, 2, 3, 3, 3, 3, 3, 3, 3, 3, 0, 0], [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 2])]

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

end J3d41d298315ee47481c7
namespace Jfcf8c537e741d8904639
structure State where
  r0 : List Int
def initial : State := ⟨([] : List Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if (decide (x > (0 : Int))) then (s.r0 ++ ([x] : List Int)) else s.r0.tail)⟩, (if (decide (x > (0 : Int))) then (0 : Int) else (s.r0.headD 0)))
def invariant (s : State) : Bool := (decide ((Int.ofNat s.r0.length) ≥ (0 : Int)))
def trials : List (List Int × List Int) := [
([0], [0]),
([1, 0], [0, 1]),
([1, 2, 3, 0, 0, 0], [0, 0, 0, 1, 2, 3]),
([1, 2, 0], [0, 0, 1]),
([1, 2, 0, 3, 0], [0, 0, 1, 0, 2]),
([1, 2, 3, 3, 3, 3, 3, 3, 3, 3, 0, 0], [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 2])]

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

end Jfcf8c537e741d8904639
namespace J8fe4b9056c97d2a80853
structure State where
  r0 : List Int
def initial : State := ⟨([] : List Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if (decide (x > (0 : Int))) then (s.r0 ++ ([x] : List Int)) else s.r0.tail)⟩, (if (decide (x > (0 : Int))) then (0 : Int) else (s.r0.headD 0)))
def invariant (s : State) : Bool := (decide ((((Int.ofNat (s.r0.count (1 : Int))) + (Int.ofNat (s.r0.count (2 : Int)))) + (Int.ofNat (s.r0.count (3 : Int)))) = (Int.ofNat s.r0.length)))
def trials : List (List Int × List Int) := [
([0], [0]),
([1, 0], [0, 1]),
([1, 2, 3, 0, 0, 0], [0, 0, 0, 1, 2, 3]),
([1, 2, 0], [0, 0, 1]),
([1, 2, 0, 3, 0], [0, 0, 1, 0, 2]),
([1, 2, 3, 3, 3, 3, 3, 3, 3, 3, 0, 0], [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 2])]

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

end J8fe4b9056c97d2a80853
namespace J41575c17e3314fcfb87c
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
([1, 2, 3, 3, 3, 3, 3, 3, 3, 3, 0, 0], [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 3, 3])]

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

end J41575c17e3314fcfb87c
namespace Jc621ace8169da86d2e7b
structure State where
  r0 : List Int
def initial : State := ⟨([] : List Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if ((decide (x > (0 : Int))) && (decide ((Int.ofNat s.r0.length) < (3 : Int)))) then (s.r0 ++ ([x] : List Int)) else (if (decide (x > (0 : Int))) then (s.r0.tail ++ ([x] : List Int)) else s.r0.tail))⟩, (if (decide (x > (0 : Int))) then (0 : Int) else (s.r0.headD 0)))
def invariant (s : State) : Bool := (decide ((Int.ofNat s.r0.length) ≤ (3 : Int)))
def trials : List (List Int × List Int) := [
([0], [0]),
([1, 0], [0, 1]),
([1, 2, 3, 0, 0, 0], [0, 0, 0, 1, 2, 3]),
([1, 2, 0], [0, 0, 1]),
([1, 2, 0, 3, 0], [0, 0, 1, 0, 2]),
([1, 2, 3, 3, 3, 3, 3, 3, 3, 3, 0, 0], [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 3, 3])]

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

end Jc621ace8169da86d2e7b
namespace J7705a170cd02187115d8
structure State where
  r0 : List Int
def initial : State := ⟨([] : List Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if (decide (x > (0 : Int))) then (s.r0 ++ ([x] : List Int)) else s.r0.tail)⟩, (if (decide (x > (0 : Int))) then (0 : Int) else (s.r0.headD 0)))
def invariant (s : State) : Bool := (decide ((Int.ofNat s.r0.length) ≤ (2 : Int)))
def trials : List (List Int × List Int) := [
([0], [0]),
([1, 0], [0, 1]),
([1, 2, 3, 0, 0, 0], [0, 0, 0, 1, 2, 3]),
([1, 2, 0], [0, 0, 1]),
([1, 2, 0, 3, 0], [0, 0, 1, 0, 2]),
([1, 2, 3, 3, 3, 3, 3, 3, 3, 3, 0, 0], [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 2])]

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

end J7705a170cd02187115d8
namespace J0afebb4b84383d91ee0d
structure State where
  r0 : List Int
def initial : State := ⟨([] : List Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if (decide (x > (0 : Int))) then ((if ((decide (x > (0 : Int))) && (decide ((Int.ofNat s.r0.length) ≥ (2 : Int)))) then s.r0.tail else s.r0) ++ ([x] : List Int)) else s.r0.tail)⟩, (if (decide (x > (0 : Int))) then (0 : Int) else (s.r0.headD 0)))
def invariant (s : State) : Bool := (decide ((Int.ofNat s.r0.length) ≥ (0 : Int)))
def trials : List (List Int × List Int) := [
([0], [0]),
([1, 0], [0, 1]),
([1, 2, 3, 0, 0, 0], [0, 0, 0, 2, 3, 0]),
([1, 2, 0], [0, 0, 1]),
([1, 2, 0, 3, 0], [0, 0, 1, 0, 2]),
([1, 2, 3, 3, 3, 3, 3, 3, 3, 3, 0, 0], [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 3, 3])]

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

end J0afebb4b84383d91ee0d
namespace J92acfc8501dc43947f1b
structure State where
  r0 : List Int
def initial : State := ⟨([] : List Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if (decide (x > (0 : Int))) then (s.r0 ++ ([x] : List Int)) else s.r0.tail)⟩, (if (decide (x > (0 : Int))) then (0 : Int) else (s.r0.headD 0)))
def invariant (s : State) : Bool := ((decide ((Int.ofNat s.r0.length) = (0 : Int))) || (decide ((s.r0.min?.getD 0) ≥ (1 : Int))))
def trials : List (List Int × List Int) := [
([0], [0]),
([1, 0], [0, 1]),
([1, 2, 3, 0, 0, 0], [0, 0, 0, 1, 2, 3]),
([1, 2, 0], [0, 0, 1]),
([1, 2, 0, 3, 0], [0, 0, 1, 0, 2]),
([1, 2, 3, 3, 3, 3, 3, 3, 3, 3, 0, 0], [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 2])]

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

end J92acfc8501dc43947f1b
namespace J53213989b62079926819
structure State where
  r0 : Int
  r1 : Int
def initial : State := ⟨(3 : Int),(0 : Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if (decide (x = (1 : Int))) then (s.r0 + (1 : Int)) else (if (decide (x = (0 : Int))) then (max (0 : Int) (s.r0 - (1 : Int))) else (if ((decide (x = (3 : Int))) && (decide (s.r1 > (0 : Int)))) then (s.r0 + (1 : Int)) else s.r0))),(if ((decide (x = (2 : Int))) && (decide (s.r0 > (0 : Int)))) then (s.r1 + (1 : Int)) else (if ((decide (x = (3 : Int))) && (decide (s.r1 > (0 : Int)))) then (s.r1 - (1 : Int)) else s.r1))⟩, (if (decide (x = (1 : Int))) then (s.r0 + (1 : Int)) else (if (decide (x = (0 : Int))) then (max (0 : Int) (s.r0 - (1 : Int))) else (if ((decide (x = (3 : Int))) && (decide (s.r1 > (0 : Int)))) then (s.r0 + (1 : Int)) else s.r0))))
def invariant (s : State) : Bool := ((decide (s.r0 ≥ (0 : Int))) && (decide (s.r1 ≥ (0 : Int))))
def trials : List (List Int × List Int) := [
([4], [3]),
([1, 0, 0], [4, 3, 2]),
([0, 0, 0, 0, 1], [2, 1, 0, 0, 1]),
([2], [3]),
([3], [3]),
([2, 2, 3, 3], [3, 3, 4, 5])]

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

end J53213989b62079926819
namespace J0dc6f779625694d4ba9e
structure State where
  r0 : Int
  r1 : List Int
def initial : State := ⟨(3 : Int),([] : List Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if (decide (x = (1 : Int))) then (s.r0 + (1 : Int)) else (if (decide (x = (0 : Int))) then (max (0 : Int) (s.r0 - (1 : Int))) else (if ((decide (x = (2 : Int))) && (decide (s.r0 > (0 : Int)))) then (s.r0 - (1 : Int)) else (if ((decide (x = (3 : Int))) && (decide ((Int.ofNat s.r1.length) > (0 : Int)))) then (s.r0 + (1 : Int)) else s.r0)))),(if ((decide (x = (2 : Int))) && (decide (s.r0 > (0 : Int)))) then (([(1 : Int)] : List Int) ++ s.r1) else (if ((decide (x = (3 : Int))) && (decide ((Int.ofNat s.r1.length) > (0 : Int)))) then (s.r1.erase (1 : Int)) else s.r1))⟩, (if (decide (x = (1 : Int))) then (s.r0 + (1 : Int)) else (if (decide (x = (0 : Int))) then (max (0 : Int) (s.r0 - (1 : Int))) else (if ((decide (x = (2 : Int))) && (decide (s.r0 > (0 : Int)))) then (s.r0 - (1 : Int)) else (if ((decide (x = (3 : Int))) && (decide ((Int.ofNat s.r1.length) > (0 : Int)))) then (s.r0 + (1 : Int)) else s.r0)))))
def invariant (s : State) : Bool := ((decide (s.r0 ≥ (0 : Int))) && (decide ((Int.ofNat s.r1.length) ≥ (0 : Int))))
def trials : List (List Int × List Int) := [
([4], [3]),
([1, 0, 0], [4, 3, 2]),
([0, 0, 0, 0, 1], [2, 1, 0, 0, 1]),
([2], [2]),
([3], [3]),
([2, 2, 3, 3], [2, 1, 2, 3])]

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

end J0dc6f779625694d4ba9e
namespace Je4dabcaec04735fc0280
structure State where
  r0 : Int
def initial : State := ⟨(3 : Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if (decide (x = (1 : Int))) then (s.r0 + (1 : Int)) else (if (decide (x = (0 : Int))) then (max (0 : Int) (s.r0 - (1 : Int))) else s.r0))⟩, (if (decide (x = (1 : Int))) then (s.r0 + (1 : Int)) else (if (decide (x = (0 : Int))) then (max (0 : Int) (s.r0 - (1 : Int))) else s.r0)))
def invariant (s : State) : Bool := (decide (s.r0 ≥ (0 : Int)))
def trials : List (List Int × List Int) := [
([4], [3]),
([1, 0, 0], [4, 3, 2]),
([0, 0, 0, 0, 1], [2, 1, 0, 0, 1]),
([2], [3]),
([3], [3]),
([2, 2, 3, 3], [3, 3, 3, 3])]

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

end Je4dabcaec04735fc0280
namespace J3fa7d29253d4364dc823
structure State where
  r0 : Int
def initial : State := ⟨(3 : Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if (decide (x = (1 : Int))) then (s.r0 + (1 : Int)) else (if ((decide (x = (0 : Int))) || (decide (x = (2 : Int)))) then (max (0 : Int) (s.r0 - (1 : Int))) else (if (decide (x = (3 : Int))) then (min (3 : Int) (s.r0 + (1 : Int))) else s.r0)))⟩, (if (decide (x = (1 : Int))) then (s.r0 + (1 : Int)) else (if ((decide (x = (0 : Int))) || (decide (x = (2 : Int)))) then (max (0 : Int) (s.r0 - (1 : Int))) else (if (decide (x = (3 : Int))) then (min (3 : Int) (s.r0 + (1 : Int))) else s.r0))))
def invariant (s : State) : Bool := (decide (s.r0 ≥ (0 : Int)))
def trials : List (List Int × List Int) := [
([4], [3]),
([1, 0, 0], [4, 3, 2]),
([0, 0, 0, 0, 1], [2, 1, 0, 0, 1]),
([2], [2]),
([3], [3]),
([2, 2, 3, 3], [2, 1, 2, 3])]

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

end J3fa7d29253d4364dc823
namespace Jac386b6387f7157e7ded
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
([2, 2, 3, 3], [2, 1, 1, 1])]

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

end Jac386b6387f7157e7ded
namespace J913bd554b51de850d682
structure State where
  r0 : Int
def initial : State := ⟨(3 : Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if ((decide (x = (0 : Int))) || (decide (x = (2 : Int)))) then (max (0 : Int) (s.r0 - (1 : Int))) else (if (decide (x = (1 : Int))) then (s.r0 + (1 : Int)) else s.r0))⟩, (if ((decide (x = (0 : Int))) || (decide (x = (2 : Int)))) then (max (0 : Int) (s.r0 - (1 : Int))) else (if (decide (x = (1 : Int))) then (s.r0 + (1 : Int)) else s.r0)))
def invariant (s : State) : Bool := (decide (s.r0 ≥ (0 : Int)))
def trials : List (List Int × List Int) := [
([4], [3]),
([1, 0, 0], [4, 3, 2]),
([0, 0, 0, 0, 1], [2, 1, 0, 0, 1]),
([2], [2]),
([3], [3]),
([2, 2, 3, 3], [2, 1, 1, 1])]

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

end J913bd554b51de850d682
