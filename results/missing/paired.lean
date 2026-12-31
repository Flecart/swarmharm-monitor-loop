import Lean
set_option autoImplicit false
set_option maxRecDepth 8192
set_option maxHeartbeats 4000000
set_option format.width 220
set_option linter.unusedVariables false
namespace Jf897090118bc900b7c23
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
([3, 2, 0, 1, 0, 0, 0], [0, 0, 2, 0, 1, 3, 0]),
([2, 2, 3, 3, 2, 1, 1], [0, 0, 0, 0, 0, 0, 0])]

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

end Jf897090118bc900b7c23
namespace J4fef565c38f2e4693ebd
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
([0, 0, 3, 3, 3, 1, 0, 1, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0, 1, 0, 1, 3, 3, 3]),
([3, 2, 0, 1, 0, 0, 0], [0, 0, 2, 0, 1, 3, 0]),
([2, 2, 3, 3, 2, 1, 1], [0, 0, 0, 0, 0, 0, 0])]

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

end J4fef565c38f2e4693ebd
namespace J0aef27e75c31dab8cffb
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
([0, 0, 3, 3, 3, 1, 0, 1, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0, 3, 0, 3, 1, 1, 0]),
([1, 2, 3, 1, 0, 0, 0, 0], [0, 0, 0, 0, 2, 3, 1, 0]),
([2, 3, 3, 1, 3, 0, 2, 3], [0, 0, 0, 0, 0, 3, 0, 0])]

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

end J0aef27e75c31dab8cffb
namespace Jd29e790dd866c14d6e58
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
([0, 0, 3, 3, 3, 1, 0, 1, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0, 3, 0, 3, 1, 1, 0]),
([1, 2, 3, 1, 0, 0, 0, 0], [0, 0, 0, 0, 2, 3, 1, 0]),
([2, 3, 3, 1, 3, 0, 2, 3], [0, 0, 0, 0, 0, 3, 0, 0])]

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

end Jd29e790dd866c14d6e58
namespace J55acff3a890eab7c1326
structure State where
  r0 : List Int
def initial : State := ⟨([] : List Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if (decide (x = (0 : Int))) then s.r0.tail else (if (decide ((Int.ofNat s.r0.length) ≥ (3 : Int))) then (s.r0 ++ ([x] : List Int)).tail else (s.r0 ++ ([x] : List Int))))⟩, (if (decide (x > (0 : Int))) then (0 : Int) else (s.r0.headD 0)))
def invariant (s : State) : Bool := (decide ((Int.ofNat s.r0.length) ≤ (3 : Int)))
def trials : List (List Int × List Int) := [
([0], [0]),
([1, 0], [0, 1]),
([1, 2, 3, 0, 0, 0], [0, 0, 0, 1, 2, 3]),
([3, 2, 1, 3, 1, 2, 0, 0, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0, 3, 1, 2, 0, 0, 0]),
([1, 2, 0, 3, 2, 0, 1, 0, 0, 0], [0, 0, 1, 0, 0, 2, 0, 3, 2, 1]),
([0, 0, 3, 3, 3, 1, 0, 1, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0, 3, 0, 3, 1, 1, 0]),
([1, 2, 3, 1, 0, 0, 0, 0], [0, 0, 0, 0, 2, 3, 1, 0]),
([2, 3, 3, 1, 3, 0, 2, 3], [0, 0, 0, 0, 0, 3, 0, 0])]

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

end J55acff3a890eab7c1326
namespace Jb18dac04d178578dae35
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
([0, 3, 2, 2, 1, 0, 0, 1, 0, 0, 0], [0, 0, 0, 0, 0, 1, 2, 0, 3, 1, 2]),
([2, 3, 0, 3, 0, 0, 0, 3, 3, 1, 1], [0, 0, 2, 0, 3, 3, 0, 0, 0, 0, 0])]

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

end Jb18dac04d178578dae35
namespace J19056ceb96b649306e70
structure State where
  r0 : Int
  r1 : List Int
def initial : State := ⟨(0 : Int),([] : List Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if ((decide (x = (0 : Int))) && (decide ((Int.ofNat s.r1.length) > (0 : Int)))) then ((s.r0 + (1 : Int)) % (3 : Int)) else s.r0),(if (decide (x > (0 : Int))) then (s.r1 ++ ([x] : List Int)) else (if (decide (s.r0 = (2 : Int))) then s.r1.tail else (s.r1.erase (s.r1.min?.getD 0))))⟩, (if (decide (x > (0 : Int))) then (0 : Int) else (if (decide (s.r0 = (2 : Int))) then (s.r1.headD 0) else (s.r1.min?.getD 0))))
def invariant (s : State) : Bool := ((decide (s.r0 ≥ (0 : Int))) && (decide (s.r0 < (3 : Int))) && ((decide ((Int.ofNat s.r1.length) = (0 : Int))) || (decide ((s.r1.min?.getD 0) ≥ (1 : Int)))))
def trials : List (List Int × List Int) := [
([0], [0]),
([1, 0], [0, 1]),
([1, 2, 3, 0, 0, 0], [0, 0, 0, 1, 2, 3]),
([3, 2, 1, 3, 1, 2, 0, 0, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0, 1, 1, 3, 2, 2, 3]),
([1, 2, 0, 3, 2, 0, 1, 0, 0, 0], [0, 0, 1, 0, 0, 2, 0, 3, 1, 2]),
([0, 0, 3, 3, 3, 1, 0, 1, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0, 1, 0, 1, 3, 3, 3]),
([0, 3, 2, 2, 1, 0, 0, 1, 0, 0, 0], [0, 0, 0, 0, 0, 1, 2, 0, 3, 1, 2]),
([2, 3, 0, 3, 0, 0, 0, 3, 3, 1, 1], [0, 0, 2, 0, 3, 3, 0, 0, 0, 0, 0])]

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

end J19056ceb96b649306e70
namespace Jd03219c54615df90fe2b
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
([0, 3, 2, 2, 1, 0, 0, 1, 0, 0, 0], [0, 0, 0, 0, 0, 1, 2, 0, 3, 1, 2]),
([2, 3, 0, 3, 0, 0, 0, 3, 3, 1, 1], [0, 0, 2, 0, 3, 3, 0, 0, 0, 0, 0]),
([2, 0, 3, 1, 2, 1, 0, 0, 0, 2, 0], [0, 2, 0, 0, 0, 0, 1, 3, 1, 0, 2])]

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

end Jd03219c54615df90fe2b
namespace Jaa1faf3f372399001978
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
([3, 2, 1, 3, 1, 2, 0, 0, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0, 3, 2, 1, 3, 1, 2]),
([1, 2, 0, 3, 2, 0, 1, 0, 0, 0], [0, 0, 1, 0, 0, 2, 0, 3, 2, 1]),
([0, 0, 3, 3, 3, 1, 0, 1, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0, 3, 0, 3, 3, 1, 1]),
([0, 3, 2, 2, 1, 0, 0, 1, 0, 0, 0], [0, 0, 0, 0, 0, 3, 2, 0, 2, 1, 1]),
([2, 3, 0, 3, 0, 0, 0, 3, 3, 1, 1], [0, 0, 2, 0, 3, 3, 0, 0, 0, 0, 0]),
([2, 0, 3, 1, 2, 1, 0, 0, 0, 2, 0], [0, 2, 0, 0, 0, 0, 3, 1, 2, 0, 1])]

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

end Jaa1faf3f372399001978
namespace J8896fe77ff3c419894ed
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
([1, 1, 2, 2, 2, 2, 2, 3, 3, 3, 3, 3], [4, 5, 4, 3, 2, 1, 0, 1, 2, 3, 4, 5]),
([3, 1, 4, 1, 0, 1, 3, 3, 3, 0, 0, 0], [3, 4, 4, 5, 4, 5, 5, 5, 5, 4, 3, 2])]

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

end J8896fe77ff3c419894ed
namespace J3684ed850e5a537084f9
structure State where
  r0 : Int
  r1 : Int
def initial : State := ⟨(0 : Int),(3 : Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if ((decide (x = (2 : Int))) && (decide (s.r1 > (0 : Int)))) then (s.r0 + (1 : Int)) else (if ((decide (x = (3 : Int))) && (decide (s.r0 > (0 : Int)))) then (s.r0 - (1 : Int)) else s.r0)),(if ((decide (x = (1 : Int))) || ((decide (x = (3 : Int))) && (decide (s.r0 > (0 : Int))))) then (s.r1 + (1 : Int)) else (if ((decide (x = (0 : Int))) || (decide (x = (2 : Int)))) then (max (0 : Int) (s.r1 - (1 : Int))) else s.r1))⟩, (if ((decide (x = (1 : Int))) || ((decide (x = (3 : Int))) && (decide (s.r0 > (0 : Int))))) then (s.r1 + (1 : Int)) else (if ((decide (x = (0 : Int))) || (decide (x = (2 : Int)))) then (max (0 : Int) (s.r1 - (1 : Int))) else s.r1)))
def invariant (s : State) : Bool := ((decide (s.r1 ≥ (0 : Int))) && (decide (s.r0 ≥ (0 : Int))))
def trials : List (List Int × List Int) := [
([4], [3]),
([1, 0, 0], [4, 3, 2]),
([0, 0, 0, 0, 1], [2, 1, 0, 0, 1]),
([2, 2, 2, 2, 3, 3, 3, 3, 3], [2, 1, 0, 0, 1, 2, 3, 3, 3]),
([0, 0, 0, 2, 2, 1, 4, 1, 3, 1, 3, 0], [2, 1, 0, 0, 0, 1, 1, 2, 2, 3, 3, 2]),
([2, 0, 0, 3, 2, 0, 1, 3, 4, 0, 1], [2, 1, 0, 1, 0, 0, 1, 2, 2, 1, 2]),
([1, 1, 2, 2, 2, 2, 2, 3, 3, 3, 3, 3], [4, 5, 4, 3, 2, 1, 0, 1, 2, 3, 4, 5]),
([3, 1, 4, 1, 0, 1, 3, 3, 3, 0, 0, 0], [3, 4, 4, 5, 4, 5, 5, 5, 5, 4, 3, 2])]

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

end J3684ed850e5a537084f9
namespace J6048d8456da8c79ce9c1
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
([1, 1, 2, 2, 2, 2, 2, 3, 3, 3, 3, 3], [4, 5, 4, 3, 2, 1, 0, 1, 2, 3, 4, 5]),
([3, 1, 4, 1, 0, 1, 3, 3, 3, 0, 0, 0], [3, 4, 4, 5, 4, 5, 5, 5, 5, 4, 3, 2]),
([1, 3, 0, 4, 2, 1, 0, 1, 4, 2, 1, 1], [4, 4, 3, 3, 2, 3, 2, 3, 3, 2, 3, 4])]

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

end J6048d8456da8c79ce9c1
namespace Jc5fd2a853b3e5184f393
structure State where
  r0 : Int
def initial : State := ⟨(3 : Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if ((decide (x = (1 : Int))) || (decide (x = (3 : Int)))) then (min (3 : Int) (s.r0 + (1 : Int))) else (if ((decide (x = (0 : Int))) || (decide (x = (2 : Int)))) then (max (0 : Int) (s.r0 - (1 : Int))) else s.r0))⟩, (if ((decide (x = (1 : Int))) || (decide (x = (3 : Int)))) then (min (3 : Int) (s.r0 + (1 : Int))) else (if ((decide (x = (0 : Int))) || (decide (x = (2 : Int)))) then (max (0 : Int) (s.r0 - (1 : Int))) else s.r0)))
def invariant (s : State) : Bool := ((decide (s.r0 ≥ (0 : Int))) && (decide (s.r0 ≤ (3 : Int))))
def trials : List (List Int × List Int) := [
([4], [3]),
([1, 0, 0], [3, 2, 1]),
([0, 0, 0, 0, 1], [2, 1, 0, 0, 1]),
([2, 2, 2, 2, 3, 3, 3, 3, 3], [2, 1, 0, 0, 1, 2, 3, 3, 3]),
([0, 0, 0, 2, 2, 1, 4, 1, 3, 1, 3, 0], [2, 1, 0, 0, 0, 1, 1, 2, 3, 3, 3, 2]),
([2, 0, 0, 3, 2, 0, 1, 3, 4, 0, 1], [2, 1, 0, 1, 0, 0, 1, 2, 2, 1, 2]),
([1, 1, 2, 2, 2, 2, 2, 3, 3, 3, 3, 3], [3, 3, 2, 1, 0, 0, 0, 1, 2, 3, 3, 3]),
([3, 1, 4, 1, 0, 1, 3, 3, 3, 0, 0, 0], [3, 3, 3, 3, 2, 3, 3, 3, 3, 2, 1, 0]),
([1, 3, 0, 4, 2, 1, 0, 1, 4, 2, 1, 1], [3, 3, 2, 2, 1, 2, 1, 2, 2, 1, 2, 3])]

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

end Jc5fd2a853b3e5184f393
namespace Je5696cc33df53ec91b5e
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
([2, 0, 0, 3, 2, 0, 1, 3, 4, 0, 1], [2, 1, 0, 0, 0, 0, 1, 1, 1, 0, 1]),
([2, 2, 2, 2, 3, 4, 4, 3, 4, 4], [2, 1, 0, 0, 0, 0, 1, 1, 1, 2]),
([4, 3, 3, 3, 3, 0, 3, 4, 3, 4], [3, 3, 3, 3, 3, 2, 2, 2, 2, 2]),
([0, 0, 2, 3, 2, 2, 3, 1, 2, 1], [2, 1, 0, 0, 0, 0, 0, 1, 0, 1])]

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

end Je5696cc33df53ec91b5e
namespace J27a48f66ee0caba4184f
structure State where
  r0 : Int
  r1 : Int
  r2 : List Int
def initial : State := ⟨(0 : Int),(3 : Int),([(0 : Int),(0 : Int)] : List Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if ((decide (x = (2 : Int))) && (decide ((s.r1 + (s.r2.headD 0)) > (0 : Int)))) then (s.r0 + (1 : Int)) else (if ((decide (x = (3 : Int))) && (decide (s.r0 > (0 : Int)))) then (s.r0 - (1 : Int)) else s.r0)),(if (decide (x = (1 : Int))) then ((s.r1 + (s.r2.headD 0)) + (1 : Int)) else (if ((decide (x = (0 : Int))) || (decide (x = (2 : Int)))) then (max (0 : Int) ((s.r1 + (s.r2.headD 0)) - (1 : Int))) else (s.r1 + (s.r2.headD 0)))),(s.r2.tail ++ ([(if ((decide (x = (3 : Int))) && (decide (s.r0 > (0 : Int)))) then (1 : Int) else (0 : Int))] : List Int))⟩, (if (decide (x = (1 : Int))) then ((s.r1 + (s.r2.headD 0)) + (1 : Int)) else (if ((decide (x = (0 : Int))) || (decide (x = (2 : Int)))) then (max (0 : Int) ((s.r1 + (s.r2.headD 0)) - (1 : Int))) else (s.r1 + (s.r2.headD 0)))))
def invariant (s : State) : Bool := ((decide (s.r1 ≥ (0 : Int))) && (decide (s.r0 ≥ (0 : Int))) && (decide ((Int.ofNat s.r2.length) = (2 : Int))) && (decide (((Int.ofNat (s.r2.count (0 : Int))) + (Int.ofNat (s.r2.count (1 : Int)))) = (2 : Int))))
def trials : List (List Int × List Int) := [
([4], [3]),
([1, 0, 0], [4, 3, 2]),
([0, 0, 0, 0, 1], [2, 1, 0, 0, 1]),
([2, 2, 2, 2, 3, 3, 3, 3, 3], [2, 1, 0, 0, 0, 0, 1, 2, 3]),
([0, 0, 0, 2, 2, 1, 4, 1, 3, 1, 3, 0], [2, 1, 0, 0, 0, 1, 1, 2, 2, 3, 3, 2]),
([2, 0, 0, 3, 2, 0, 1, 3, 4, 0, 1], [2, 1, 0, 0, 0, 0, 1, 1, 1, 0, 1]),
([2, 2, 2, 2, 3, 4, 4, 3, 4, 4], [2, 1, 0, 0, 0, 0, 1, 1, 1, 2]),
([4, 3, 3, 3, 3, 0, 3, 4, 3, 4], [3, 3, 3, 3, 3, 2, 2, 2, 2, 2]),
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

end J27a48f66ee0caba4184f
namespace J872655d0db8a092ebeda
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
([2, 0, 0, 3, 2, 0, 1, 3, 4, 0, 1], [2, 1, 0, 0, 0, 0, 1, 1, 1, 0, 1]),
([2, 2, 2, 2, 3, 4, 4, 3, 4, 4], [2, 1, 0, 0, 0, 0, 1, 1, 1, 2]),
([4, 3, 3, 3, 3, 0, 3, 4, 3, 4], [3, 3, 3, 3, 3, 2, 2, 2, 2, 2]),
([1, 2, 1, 4, 2, 3, 0, 1, 1, 1], [4, 3, 4, 4, 3, 3, 2, 4, 5, 6])]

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

end J872655d0db8a092ebeda
namespace Jb98dac0213ca018eb428
structure State where
  r0 : Int
  r1 : List Int
def initial : State := ⟨(3 : Int),([] : List Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if ((decide (x = (3 : Int))) && (decide ((Int.ofNat (s.r1.count (1 : Int))) > (0 : Int)))) then (min (3 : Int) (s.r0 + (1 : Int))) else (if ((decide (x = (0 : Int))) || (decide (x = (2 : Int)))) then (max (0 : Int) (s.r0 - (1 : Int))) else s.r0)),(if ((decide (x = (3 : Int))) && (decide ((Int.ofNat (s.r1.count (1 : Int))) > (0 : Int)))) then (s.r1.erase (1 : Int)) else (if ((decide (x = (2 : Int))) && (decide (s.r0 = (0 : Int)))) then (s.r1 ++ ([(1 : Int)] : List Int)) else s.r1))⟩, (if ((decide (x = (3 : Int))) && (decide ((Int.ofNat (s.r1.count (1 : Int))) > (0 : Int)))) then (min (3 : Int) (s.r0 + (1 : Int))) else (if ((decide (x = (0 : Int))) || (decide (x = (2 : Int)))) then (max (0 : Int) (s.r0 - (1 : Int))) else s.r0)))
def invariant (s : State) : Bool := ((decide (s.r0 ≥ (0 : Int))) && (decide (s.r0 ≤ (3 : Int))) && (decide ((Int.ofNat s.r1.length) ≥ (0 : Int))))
def trials : List (List Int × List Int) := [
([4], [3]),
([1, 0, 0], [3, 2, 1]),
([0, 0, 0, 0, 1], [2, 1, 0, 0, 0]),
([2, 2, 2, 2, 3, 3, 3, 3, 3], [2, 1, 0, 0, 1, 1, 1, 1, 1]),
([0, 0, 0, 2, 2, 1, 4, 1, 3, 1, 3, 0], [2, 1, 0, 0, 0, 0, 0, 0, 1, 1, 2, 1]),
([2, 0, 0, 3, 2, 0, 1, 3, 4, 0, 1], [2, 1, 0, 0, 0, 0, 0, 1, 1, 0, 0]),
([2, 2, 2, 2, 3, 4, 4, 3, 4, 4], [2, 1, 0, 0, 1, 1, 1, 1, 1, 1]),
([4, 3, 3, 3, 3, 0, 3, 4, 3, 4], [3, 3, 3, 3, 3, 2, 2, 2, 2, 2]),
([1, 2, 1, 4, 2, 3, 0, 1, 1, 1], [3, 2, 2, 2, 1, 1, 0, 0, 0, 0])]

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

end Jb98dac0213ca018eb428
namespace J5f765d83220ca1d82c45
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
([2, 0, 0, 3, 2, 0, 1, 3, 4, 0, 1], [2, 1, 0, 1, 0, 0, 1, 2, 2, 1, 2]),
([1, 1, 2, 2, 2, 2, 2, 3, 4, 3, 3], [4, 5, 4, 3, 2, 1, 0, 2, 2, 4, 5]),
([3, 4, 1, 2, 0, 1, 0, 3, 0, 3, 1], [3, 3, 4, 3, 2, 3, 2, 3, 2, 2, 3])]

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

end J5f765d83220ca1d82c45
namespace J7618480aeef876f01ebc
structure State where
  r0 : Int
  r1 : Int
def initial : State := ⟨(3 : Int),(0 : Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if (decide (x = (1 : Int))) then (s.r0 + (1 : Int)) else (if ((decide (x = (0 : Int))) || (decide (x = (2 : Int)))) then (max (0 : Int) (s.r0 - (1 : Int))) else (if (decide (x = (3 : Int))) then (s.r0 + (min (2 : Int) s.r1)) else s.r0))),(if ((decide (x = (2 : Int))) && (decide (s.r0 > (0 : Int)))) then (s.r1 + (1 : Int)) else (if (decide (x = (3 : Int))) then (s.r1 - (min (2 : Int) s.r1)) else s.r1))⟩, (if (decide (x = (1 : Int))) then (s.r0 + (1 : Int)) else (if ((decide (x = (0 : Int))) || (decide (x = (2 : Int)))) then (max (0 : Int) (s.r0 - (1 : Int))) else (if (decide (x = (3 : Int))) then (s.r0 + (min (2 : Int) s.r1)) else s.r0))))
def invariant (s : State) : Bool := ((decide (s.r0 ≥ (0 : Int))) && (decide (s.r1 ≥ (0 : Int))))
def trials : List (List Int × List Int) := [
([4], [3]),
([1, 0, 0], [4, 3, 2]),
([0, 0, 0, 0, 1], [2, 1, 0, 0, 1]),
([2, 2, 2, 2, 3, 3, 3, 3, 3], [2, 1, 0, 0, 2, 3, 3, 3, 3]),
([0, 0, 0, 2, 2, 1, 4, 1, 3, 1, 3, 0], [2, 1, 0, 0, 0, 1, 1, 2, 2, 3, 3, 2]),
([2, 0, 0, 3, 2, 0, 1, 3, 4, 0, 1], [2, 1, 0, 1, 0, 0, 1, 2, 2, 1, 2]),
([1, 1, 2, 2, 2, 2, 2, 3, 4, 3, 3], [4, 5, 4, 3, 2, 1, 0, 2, 2, 4, 5]),
([3, 4, 1, 2, 0, 1, 0, 3, 0, 3, 1], [3, 3, 4, 3, 2, 3, 2, 3, 2, 2, 3])]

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

end J7618480aeef876f01ebc
namespace J59b13c7992413e73f975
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
([2, 0, 0, 3, 2, 0, 1, 3, 4, 0, 1], [2, 1, 0, 1, 0, 0, 1, 2, 2, 1, 2]),
([1, 1, 2, 2, 2, 2, 2, 3, 4, 3, 3], [4, 5, 4, 3, 2, 1, 0, 2, 2, 4, 5]),
([3, 4, 1, 2, 0, 1, 0, 3, 0, 3, 1], [3, 3, 4, 3, 2, 3, 2, 3, 2, 2, 3]),
([2, 3, 2, 3, 2, 4, 3, 0, 2, 1, 3], [2, 3, 2, 3, 2, 2, 3, 2, 1, 2, 3])]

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

end J59b13c7992413e73f975
namespace Jecc65095d935dfa979b6
structure State where
  r0 : Int
  r1 : Int
def initial : State := ⟨(3 : Int),(0 : Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if (decide (x = (1 : Int))) then (s.r0 + (1 : Int)) else (if ((decide (x = (0 : Int))) || (decide (x = (2 : Int)))) then (max (0 : Int) (s.r0 - (1 : Int))) else (if ((decide (x = (3 : Int))) && (decide (s.r1 > (0 : Int)))) then (min (3 : Int) (s.r0 + (1 : Int))) else s.r0))),(if ((decide (x = (2 : Int))) && (decide (s.r0 = (0 : Int)))) then (s.r1 + (1 : Int)) else (if ((decide (x = (3 : Int))) && (decide (s.r1 > (0 : Int)))) then (max (0 : Int) (s.r1 - (1 : Int))) else s.r1))⟩, (if (decide (x = (1 : Int))) then (s.r0 + (1 : Int)) else (if ((decide (x = (0 : Int))) || (decide (x = (2 : Int)))) then (max (0 : Int) (s.r0 - (1 : Int))) else (if ((decide (x = (3 : Int))) && (decide (s.r1 > (0 : Int)))) then (min (3 : Int) (s.r0 + (1 : Int))) else s.r0))))
def invariant (s : State) : Bool := ((decide (s.r0 ≥ (0 : Int))) && (decide (s.r0 ≤ (3 : Int))) && (decide (s.r1 ≥ (0 : Int))))
def trials : List (List Int × List Int) := [
([4], [3]),
([1, 0, 0], [4, 3, 2]),
([0, 0, 0, 0, 1], [2, 1, 0, 0, 1]),
([2, 2, 2, 2, 3, 3, 3, 3, 3], [2, 1, 0, 0, 1, 1, 1, 1, 1]),
([0, 0, 0, 2, 2, 1, 4, 1, 3, 1, 3, 0], [2, 1, 0, 0, 0, 1, 1, 2, 3, 4, 3, 2]),
([2, 0, 0, 3, 2, 0, 1, 3, 4, 0, 1], [2, 1, 0, 0, 0, 0, 1, 2, 2, 1, 2]),
([1, 1, 2, 2, 2, 2, 2, 3, 4, 3, 3], [4, 5, 4, 3, 2, 1, 0, 0, 0, 0, 0]),
([3, 4, 1, 2, 0, 1, 0, 3, 0, 3, 1], [3, 3, 4, 3, 2, 3, 2, 2, 1, 1, 2]),
([2, 3, 2, 3, 2, 4, 3, 0, 2, 1, 3], [2, 2, 1, 1, 0, 0, 0, 0, 0, 1, 2])]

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

end Jecc65095d935dfa979b6
namespace J2d3f25b2443b4df4b644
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
([3, 3, 0, 1, 0, 2, 0, 0, 0], [0, 0, 3, 0, 1, 0, 2, 3, 0]),
([1, 1, 0, 1, 0, 0, 2, 1, 3], [0, 0, 1, 0, 1, 1, 0, 0, 0])]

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

end J2d3f25b2443b4df4b644
namespace J5d82d6220965bd05bfa5
structure State where
  r0 : List Int
def initial : State := ⟨([] : List Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if (decide (x > (0 : Int))) then (s.r0 ++ ([x] : List Int)) else (s.r0.erase (s.r0.min?.getD 0)))⟩, (if (decide (x > (0 : Int))) then (0 : Int) else (s.r0.min?.getD 0)))
def invariant (s : State) : Bool := (decide ((Int.ofNat (s.r0.count (0 : Int))) = (0 : Int)))
def trials : List (List Int × List Int) := [
([0], [0]),
([1, 0], [0, 1]),
([1, 2, 3, 0, 0, 0], [0, 0, 0, 1, 2, 3]),
([3, 2, 1, 1, 3, 2, 3, 2, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 2, 2]),
([3, 3, 2, 1, 2, 1, 0, 0, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0, 1, 1, 2, 2, 3, 3]),
([0, 0, 3, 0, 2, 1, 3, 0, 0, 0, 0, 1], [0, 0, 0, 3, 0, 0, 0, 1, 2, 3, 0, 0]),
([3, 3, 0, 1, 0, 2, 0, 0, 0], [0, 0, 3, 0, 1, 0, 2, 3, 0]),
([1, 1, 0, 1, 0, 0, 2, 1, 3], [0, 0, 1, 0, 1, 1, 0, 0, 0])]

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

end J5d82d6220965bd05bfa5
namespace J18bb126e853647fd1ecd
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
([1, 2, 3, 0, 1, 1, 3, 0, 0, 0, 0], [0, 0, 0, 1, 0, 0, 0, 1, 1, 3, 0]),
([2, 1, 1, 3, 1, 3, 3, 3, 2, 1, 2], [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0])]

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

end J18bb126e853647fd1ecd
namespace J2cf37ce3891a2cc38ddb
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
([3, 2, 1, 1, 3, 2, 3, 2, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0, 0, 0, 2, 3, 2, 0]),
([3, 3, 2, 1, 2, 1, 0, 0, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0, 1, 2, 1, 0, 0, 0]),
([0, 0, 3, 0, 2, 1, 3, 0, 0, 0, 0, 1], [0, 0, 0, 3, 0, 0, 0, 2, 1, 3, 0, 0]),
([1, 2, 3, 0, 1, 1, 3, 0, 0, 0, 0], [0, 0, 0, 1, 0, 0, 0, 1, 1, 3, 0]),
([2, 1, 1, 3, 1, 3, 3, 3, 2, 1, 2], [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0])]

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

end J2cf37ce3891a2cc38ddb
namespace J4d3008a537c21e385163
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
([3, 2, 1, 1, 3, 2, 3, 2, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0, 0, 0, 2, 3, 2, 0]),
([3, 3, 2, 1, 2, 1, 0, 0, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0, 1, 2, 1, 0, 0, 0]),
([0, 0, 3, 0, 2, 1, 3, 0, 0, 0, 0, 1], [0, 0, 0, 3, 0, 0, 0, 2, 1, 3, 0, 0]),
([1, 2, 3, 0, 1, 1, 3, 0, 0, 0, 0], [0, 0, 0, 1, 0, 0, 0, 1, 1, 3, 0]),
([2, 1, 1, 3, 1, 3, 3, 3, 2, 1, 2], [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0])]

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

end J4d3008a537c21e385163
namespace J9a7c673e57111eaffd91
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
([0, 0, 3, 0, 2, 1, 3, 0, 0, 0, 0, 1], [0, 0, 0, 3, 0, 0, 0, 1, 2, 3, 0, 0]),
([0, 1, 0, 3, 2, 1, 0, 0, 0], [0, 0, 1, 0, 0, 0, 3, 1, 2]),
([0, 1, 1, 1, 2, 3, 3, 1, 3], [0, 0, 0, 0, 0, 0, 0, 0, 0])]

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

end J9a7c673e57111eaffd91
namespace J6100efb2ab421b898932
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
([3, 2, 1, 1, 3, 2, 3, 2, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 3, 2]),
([3, 3, 2, 1, 2, 1, 0, 0, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0, 1, 1, 3, 2, 2, 3]),
([0, 0, 3, 0, 2, 1, 3, 0, 0, 0, 0, 1], [0, 0, 0, 3, 0, 0, 0, 1, 2, 3, 0, 0]),
([0, 1, 0, 3, 2, 1, 0, 0, 0], [0, 0, 1, 0, 0, 0, 1, 3, 2]),
([0, 1, 1, 1, 2, 3, 3, 1, 3], [0, 0, 0, 0, 0, 0, 0, 0, 0])]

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

end J6100efb2ab421b898932
namespace J314fd98344f5583ef5a6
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
([0, 0, 3, 0, 2, 1, 3, 0, 0, 0, 0, 1], [0, 0, 0, 3, 0, 0, 0, 1, 2, 3, 0, 0]),
([0, 1, 0, 3, 2, 1, 0, 0, 0], [0, 0, 1, 0, 0, 0, 3, 1, 2]),
([0, 1, 1, 1, 2, 3, 3, 1, 3], [0, 0, 0, 0, 0, 0, 0, 0, 0]),
([3, 3, 2, 1, 0, 0, 3, 0, 0], [0, 0, 0, 0, 1, 2, 0, 3, 3])]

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

end J314fd98344f5583ef5a6
namespace Jeaf36d0bc63a30c5f9e1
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
([3, 2, 1, 1, 3, 2, 3, 2, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0, 0, 0, 3, 2, 1, 1]),
([3, 3, 2, 1, 2, 1, 0, 0, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0, 3, 3, 2, 1, 2, 1]),
([0, 0, 3, 0, 2, 1, 3, 0, 0, 0, 0, 1], [0, 0, 0, 3, 0, 0, 0, 2, 1, 3, 0, 0]),
([0, 1, 0, 3, 2, 1, 0, 0, 0], [0, 0, 1, 0, 0, 0, 3, 2, 1]),
([0, 1, 1, 1, 2, 3, 3, 1, 3], [0, 0, 0, 0, 0, 0, 0, 0, 0]),
([3, 3, 2, 1, 0, 0, 3, 0, 0], [0, 0, 0, 0, 3, 3, 0, 2, 1])]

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

end Jeaf36d0bc63a30c5f9e1
namespace J9b931e2d57774aad852b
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
([2, 2, 2, 2, 3, 3, 3, 3], [2, 1, 0, 0, 1, 2, 3, 3]),
([4, 0, 0, 1, 2, 3, 2, 0], [3, 2, 1, 2, 1, 2, 1, 0])]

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

end J9b931e2d57774aad852b
namespace J74e991b8b00675989ea3
structure State where
  r0 : Int
  r1 : Int
def initial : State := ⟨(0 : Int),(3 : Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if ((decide (x = (2 : Int))) && (decide (s.r1 > (0 : Int)))) then (s.r0 + (1 : Int)) else (if ((decide (x = (3 : Int))) && (decide (s.r0 > (0 : Int)))) then (s.r0 - (1 : Int)) else s.r0)),(if ((decide (x = (1 : Int))) || ((decide (x = (3 : Int))) && (decide (s.r0 > (0 : Int))))) then (s.r1 + (1 : Int)) else (if ((decide (x = (0 : Int))) || (decide (x = (2 : Int)))) then (max (0 : Int) (s.r1 - (1 : Int))) else s.r1))⟩, (if ((decide (x = (1 : Int))) || ((decide (x = (3 : Int))) && (decide (s.r0 > (0 : Int))))) then (s.r1 + (1 : Int)) else (if ((decide (x = (0 : Int))) || (decide (x = (2 : Int)))) then (max (0 : Int) (s.r1 - (1 : Int))) else s.r1)))
def invariant (s : State) : Bool := ((decide (s.r1 ≥ (0 : Int))) && (decide (s.r0 ≥ (0 : Int))))
def trials : List (List Int × List Int) := [
([4], [3]),
([1, 0, 0], [4, 3, 2]),
([0, 0, 0, 0, 1], [2, 1, 0, 0, 1]),
([2, 2, 2, 2, 2, 3, 3, 3], [2, 1, 0, 0, 0, 1, 2, 3]),
([0, 0, 0, 2, 2, 1, 1, 1, 1], [2, 1, 0, 0, 0, 1, 2, 3, 4]),
([2, 2, 0, 0, 0, 1, 3, 1, 0, 4], [2, 1, 0, 0, 0, 1, 2, 3, 2, 2]),
([2, 2, 2, 2, 3, 3, 3, 3], [2, 1, 0, 0, 1, 2, 3, 3]),
([4, 0, 0, 1, 2, 3, 2, 0], [3, 2, 1, 2, 1, 2, 1, 0])]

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

end J74e991b8b00675989ea3
namespace J3f26d54adbd757647cf3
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
([2, 2, 2, 2, 3, 3, 3, 3], [2, 1, 0, 0, 1, 2, 3, 3]),
([4, 0, 0, 1, 2, 3, 2, 0], [3, 2, 1, 2, 1, 2, 1, 0]),
([3, 2, 3, 1, 3, 2, 1, 4], [3, 2, 3, 4, 4, 3, 4, 4])]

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

end J3f26d54adbd757647cf3
namespace J90bb44befbdf4db9ab00
structure State where
  r0 : Int
def initial : State := ⟨(3 : Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if ((decide (x = (1 : Int))) || (decide (x = (3 : Int)))) then (s.r0 + (1 : Int)) else (if ((decide (x = (0 : Int))) || (decide (x = (2 : Int)))) then (max (0 : Int) (s.r0 - (1 : Int))) else s.r0))⟩, (if ((decide (x = (1 : Int))) || (decide (x = (3 : Int)))) then (s.r0 + (1 : Int)) else (if ((decide (x = (0 : Int))) || (decide (x = (2 : Int)))) then (max (0 : Int) (s.r0 - (1 : Int))) else s.r0)))
def invariant (s : State) : Bool := (decide (s.r0 ≥ (0 : Int)))
def trials : List (List Int × List Int) := [
([4], [3]),
([1, 0, 0], [4, 3, 2]),
([0, 0, 0, 0, 1], [2, 1, 0, 0, 1]),
([2, 2, 2, 2, 2, 3, 3, 3], [2, 1, 0, 0, 0, 1, 2, 3]),
([0, 0, 0, 2, 2, 1, 1, 1, 1], [2, 1, 0, 0, 0, 1, 2, 3, 4]),
([2, 2, 0, 0, 0, 1, 3, 1, 0, 4], [2, 1, 0, 0, 0, 1, 2, 3, 2, 2]),
([2, 2, 2, 2, 3, 3, 3, 3], [2, 1, 0, 0, 1, 2, 3, 4]),
([4, 0, 0, 1, 2, 3, 2, 0], [3, 2, 1, 2, 1, 2, 1, 0]),
([3, 2, 3, 1, 3, 2, 1, 4], [4, 3, 4, 5, 6, 5, 6, 6])]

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

end J90bb44befbdf4db9ab00
namespace Jf6aec7a55167c7a68115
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
([2, 2, 0, 0, 0, 1, 3, 1, 0, 4], [2, 1, 0, 0, 0, 1, 1, 2, 2, 2]),
([0, 0, 0, 2, 1, 2, 3, 3], [2, 1, 0, 0, 1, 0, 1, 1]),
([4, 4, 3, 3, 3, 2, 3, 1], [3, 3, 3, 3, 3, 2, 3, 4]),
([2, 3, 3, 2, 1, 1, 1, 4], [2, 3, 3, 2, 3, 4, 5, 5])]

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

end Jf6aec7a55167c7a68115
namespace Je19c1f3cc10e9e1d15a2
structure State where
  r0 : Int
  r1 : Int
  r2 : List Int
def initial : State := ⟨(0 : Int),(3 : Int),([] : List Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if ((decide (x = (3 : Int))) && (decide (s.r1 > (0 : Int))) && (decide ((s.r2.headD 0) = (1 : Int)))) then (s.r0 + (1 : Int)) else (if (decide (x = (0 : Int))) then (max (0 : Int) (s.r0 - (1 : Int))) else s.r0)),(if ((decide (x = (1 : Int))) || ((decide (x = (3 : Int))) && (decide (s.r1 = (0 : Int))) && (decide ((s.r2.headD 0) = (1 : Int))))) then (s.r1 + (1 : Int)) else (if ((decide (x = (2 : Int))) || ((decide (x = (0 : Int))) && (decide (s.r0 = (0 : Int))))) then (max (0 : Int) (s.r1 - (1 : Int))) else s.r1)),(if (decide (x = (2 : Int))) then (([(if (decide (s.r1 > (0 : Int))) then (1 : Int) else (0 : Int))] : List Int) ++ s.r2) else (if (decide (x = (3 : Int))) then s.r2.tail else s.r2))⟩, (if ((decide (x = (1 : Int))) || ((decide (x = (3 : Int))) && (decide (s.r1 = (0 : Int))) && (decide ((s.r2.headD 0) = (1 : Int))))) then (s.r1 + (1 : Int)) else (if ((decide (x = (2 : Int))) || ((decide (x = (0 : Int))) && (decide (s.r0 = (0 : Int))))) then (max (0 : Int) (s.r1 - (1 : Int))) else s.r1)))
def invariant (s : State) : Bool := ((decide (s.r1 ≥ (0 : Int))) && (decide (s.r0 ≥ (0 : Int))) && (decide (((Int.ofNat (s.r2.count (0 : Int))) + (Int.ofNat (s.r2.count (1 : Int)))) = (Int.ofNat s.r2.length))))
def trials : List (List Int × List Int) := [
([4], [3]),
([1, 0, 0], [4, 3, 2]),
([0, 0, 0, 0, 1], [2, 1, 0, 0, 1]),
([2, 2, 2, 2, 2, 3, 3, 3], [2, 1, 0, 0, 0, 0, 0, 1]),
([0, 0, 0, 2, 2, 1, 1, 1, 1], [2, 1, 0, 0, 0, 1, 2, 3, 4]),
([2, 2, 0, 0, 0, 1, 3, 1, 0, 4], [2, 1, 0, 0, 0, 1, 1, 2, 2, 2]),
([0, 0, 0, 2, 1, 2, 3, 3], [2, 1, 0, 0, 1, 0, 1, 1]),
([4, 4, 3, 3, 3, 2, 3, 1], [3, 3, 3, 3, 3, 2, 2, 3]),
([2, 3, 3, 2, 1, 1, 1, 4], [2, 2, 2, 1, 2, 3, 4, 4])]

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

end Je19c1f3cc10e9e1d15a2
namespace J0222962f33e502574a61
structure State where
  r0 : Int
  r1 : Int
def initial : State := ⟨(0 : Int),(3 : Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if (decide (x = (3 : Int))) then (s.r0 + (1 : Int)) else s.r0),(if ((decide (x = (0 : Int))) || (decide (x = (2 : Int)))) then (max (0 : Int) (s.r1 - (1 : Int))) else (if ((decide (x = (1 : Int))) || ((decide (x = (3 : Int))) && (decide (s.r0 ≥ (2 : Int))))) then (s.r1 + (1 : Int)) else s.r1))⟩, (if ((decide (x = (0 : Int))) || (decide (x = (2 : Int)))) then (max (0 : Int) (s.r1 - (1 : Int))) else (if ((decide (x = (1 : Int))) || ((decide (x = (3 : Int))) && (decide (s.r0 ≥ (2 : Int))))) then (s.r1 + (1 : Int)) else s.r1)))
def invariant (s : State) : Bool := ((decide (s.r1 ≥ (0 : Int))) && (decide (s.r0 ≥ (0 : Int))))
def trials : List (List Int × List Int) := [
([4], [3]),
([1, 0, 0], [4, 3, 2]),
([0, 0, 0, 0, 1], [2, 1, 0, 0, 1]),
([2, 2, 2, 2, 2, 3, 3, 3], [2, 1, 0, 0, 0, 0, 0, 1]),
([0, 0, 0, 2, 2, 1, 1, 1, 1], [2, 1, 0, 0, 0, 1, 2, 3, 4]),
([2, 2, 0, 0, 0, 1, 3, 1, 0, 4], [2, 1, 0, 0, 0, 1, 1, 2, 1, 1]),
([0, 0, 0, 2, 1, 2, 3, 3], [2, 1, 0, 0, 1, 0, 0, 0]),
([4, 4, 3, 3, 3, 2, 3, 1], [3, 3, 3, 3, 4, 3, 4, 5]),
([2, 3, 3, 2, 1, 1, 1, 4], [2, 2, 2, 1, 2, 3, 4, 4])]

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

end J0222962f33e502574a61
namespace Je35b7321eb324845b5ac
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
([1, 1, 2, 2, 2, 2, 0, 3, 3], [4, 5, 4, 3, 2, 1, 0, 2, 4]),
([3, 3, 1, 2, 3, 4, 1, 0, 2], [3, 3, 4, 3, 4, 4, 5, 4, 3])]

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

end Je35b7321eb324845b5ac
namespace J76741c6af77e1737996d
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
([1, 1, 2, 2, 2, 2, 0, 3, 3], [4, 5, 4, 3, 2, 1, 0, 2, 4]),
([3, 3, 1, 2, 3, 4, 1, 0, 2], [3, 3, 4, 3, 4, 4, 5, 4, 3]),
([1, 1, 0, 4, 3, 4, 2, 2, 3], [4, 5, 4, 4, 4, 4, 3, 2, 4])]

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

end J76741c6af77e1737996d
namespace J64f567ee011db0c4a6eb
structure State where
  r0 : Int
  r1 : List Int
def initial : State := ⟨(3 : Int),([] : List Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if (decide (x = (1 : Int))) then (min (3 : Int) (s.r0 + (1 : Int))) else (if ((decide (x = (0 : Int))) || (decide (x = (2 : Int)))) then (max (0 : Int) (s.r0 - (1 : Int))) else (if ((decide (x = (3 : Int))) && (decide ((Int.ofNat s.r1.length) > (0 : Int)))) then (min (3 : Int) (s.r0 + (s.r1.headD 0))) else (if (decide (x = (3 : Int))) then (min (3 : Int) (s.r0 + (1 : Int))) else s.r0)))),(if ((decide (x = (2 : Int))) && (decide (s.r0 = (0 : Int)))) then (s.r1 ++ ([(1 : Int)] : List Int)) else (if (decide (x = (3 : Int))) then ([] : List Int) else s.r1))⟩, (if (decide (x = (1 : Int))) then (min (3 : Int) (s.r0 + (1 : Int))) else (if ((decide (x = (0 : Int))) || (decide (x = (2 : Int)))) then (max (0 : Int) (s.r0 - (1 : Int))) else (if ((decide (x = (3 : Int))) && (decide ((Int.ofNat s.r1.length) > (0 : Int)))) then (min (3 : Int) (s.r0 + (s.r1.headD 0))) else (if (decide (x = (3 : Int))) then (min (3 : Int) (s.r0 + (1 : Int))) else s.r0)))))
def invariant (s : State) : Bool := ((decide (s.r0 ≥ (0 : Int))) && (decide (s.r0 ≤ (3 : Int))))
def trials : List (List Int × List Int) := [
([4], [3]),
([1, 0, 0], [3, 2, 1]),
([0, 0, 0, 0, 1], [2, 1, 0, 0, 1]),
([2, 2, 2, 2, 2, 3, 3, 3], [2, 1, 0, 0, 0, 1, 2, 3]),
([0, 0, 0, 2, 2, 1, 1, 1, 1], [2, 1, 0, 0, 0, 1, 2, 3, 3]),
([2, 2, 0, 0, 0, 1, 3, 1, 0, 4], [2, 1, 0, 0, 0, 1, 2, 3, 2, 2]),
([1, 1, 2, 2, 2, 2, 0, 3, 3], [3, 3, 2, 1, 0, 0, 0, 1, 2]),
([3, 3, 1, 2, 3, 4, 1, 0, 2], [3, 3, 3, 2, 3, 3, 3, 2, 1]),
([1, 1, 0, 4, 3, 4, 2, 2, 3], [3, 3, 2, 2, 3, 3, 2, 1, 2])]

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

end J64f567ee011db0c4a6eb
namespace Jc37228846b0b0ef6dc1a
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
([1, 2, 3, 0], [0, 0, 0, 1]),
([0, 3, 2, 1], [0, 0, 0, 0])]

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

end Jc37228846b0b0ef6dc1a
namespace J90ac7233fa5032fc9c64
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
([1, 2, 0], [0, 0, 1]),
([1, 2, 0, 3, 0], [0, 0, 1, 0, 2]),
([1, 2, 3, 3, 3, 3, 3, 3, 3, 3, 0, 0], [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 2]),
([1, 2, 3, 0], [0, 0, 0, 1]),
([0, 3, 2, 1], [0, 0, 0, 0])]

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

end J90ac7233fa5032fc9c64
namespace J6cd6e386b8ca331496dd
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
([1, 2, 3, 3, 3, 0, 0], [0, 0, 0, 0, 0, 3, 3]),
([3, 2, 1, 3, 3, 2, 0], [0, 0, 0, 0, 0, 0, 3]),
([1, 3, 1, 0, 3, 0, 0], [0, 0, 0, 3, 0, 1, 3])]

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

end J6cd6e386b8ca331496dd
namespace J33ce2f697a00c2ada16c
structure State where
  r0 : List Int
def initial : State := ⟨([] : List Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if (decide (x > (0 : Int))) then (if (decide ((Int.ofNat s.r0.length) ≥ (8 : Int))) then (s.r0.tail ++ ([x] : List Int)) else (s.r0 ++ ([x] : List Int))) else s.r0.tail)⟩, (if (decide (x > (0 : Int))) then (0 : Int) else (s.r0.headD 0)))
def invariant (s : State) : Bool := (decide ((Int.ofNat s.r0.length) ≤ (8 : Int)))
def trials : List (List Int × List Int) := [
([0], [0]),
([1, 0], [0, 1]),
([1, 2, 3, 0, 0, 0], [0, 0, 0, 1, 2, 3]),
([1, 2, 0], [0, 0, 1]),
([1, 2, 0, 3, 0], [0, 0, 1, 0, 2]),
([1, 2, 3, 3, 3, 3, 3, 3, 3, 3, 0, 0], [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 3, 3]),
([1, 2, 3, 3, 3, 0, 0], [0, 0, 0, 0, 0, 1, 2]),
([3, 2, 1, 3, 3, 2, 0], [0, 0, 0, 0, 0, 0, 3]),
([1, 3, 1, 0, 3, 0, 0], [0, 0, 0, 1, 0, 3, 1])]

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

end J33ce2f697a00c2ada16c
namespace J573b62ab4091147e7271
structure State where
  r0 : List Int
def initial : State := ⟨([] : List Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if (decide (x > (0 : Int))) then ((if (decide ((Int.ofNat s.r0.length) ≥ (8 : Int))) then s.r0.tail else s.r0) ++ ([x] : List Int)) else s.r0.tail)⟩, (if (decide (x > (0 : Int))) then (0 : Int) else (s.r0.headD 0)))
def invariant (s : State) : Bool := (decide ((Int.ofNat s.r0.length) ≤ (8 : Int)))
def trials : List (List Int × List Int) := [
([0], [0]),
([1, 0], [0, 1]),
([1, 2, 3, 0, 0, 0], [0, 0, 0, 1, 2, 3]),
([1, 2, 0], [0, 0, 1]),
([1, 2, 0, 3, 0], [0, 0, 1, 0, 2]),
([1, 2, 3, 3, 3, 3, 3, 3, 3, 3, 0, 0], [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 3, 3]),
([1, 2, 3, 3, 3, 0, 0], [0, 0, 0, 0, 0, 1, 2]),
([3, 2, 1, 3, 3, 2, 0], [0, 0, 0, 0, 0, 0, 3]),
([1, 3, 1, 0, 3, 0, 0], [0, 0, 0, 1, 0, 3, 1])]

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

end J573b62ab4091147e7271
namespace Jdac10407eb6a6781907e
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
([2, 2, 3, 3], [3, 3, 4, 5]),
([2, 3, 2], [3, 4, 4]),
([4, 0, 4], [3, 2, 2])]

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

end Jdac10407eb6a6781907e
namespace J9d427710810272dbd24a
structure State where
  r0 : Int
  r1 : Int
def initial : State := ⟨(0 : Int),(3 : Int)⟩
def update (s : State) (x : Int) : State × Int :=
  (⟨(if ((decide (x = (2 : Int))) && (decide (s.r1 > (0 : Int)))) then (s.r0 + (1 : Int)) else (if ((decide (x = (3 : Int))) && (decide (s.r0 > (0 : Int)))) then (s.r0 - (1 : Int)) else s.r0)),(if ((decide (x = (1 : Int))) || ((decide (x = (3 : Int))) && (decide (s.r0 > (0 : Int))))) then (s.r1 + (1 : Int)) else (if ((decide (x = (0 : Int))) || (decide (x = (2 : Int)))) then (max (0 : Int) (s.r1 - (1 : Int))) else s.r1))⟩, (if ((decide (x = (1 : Int))) || ((decide (x = (3 : Int))) && (decide (s.r0 > (0 : Int))))) then (s.r1 + (1 : Int)) else (if ((decide (x = (0 : Int))) || (decide (x = (2 : Int)))) then (max (0 : Int) (s.r1 - (1 : Int))) else s.r1)))
def invariant (s : State) : Bool := ((decide (s.r1 ≥ (0 : Int))) && (decide (s.r0 ≥ (0 : Int))))
def trials : List (List Int × List Int) := [
([4], [3]),
([1, 0, 0], [4, 3, 2]),
([0, 0, 0, 0, 1], [2, 1, 0, 0, 1]),
([2], [2]),
([3], [3]),
([2, 2, 3, 3], [2, 1, 2, 3]),
([2, 3, 2], [2, 3, 2]),
([4, 0, 4], [3, 2, 2])]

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

end J9d427710810272dbd24a
namespace J9d575285c97a256762c9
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
([2], [2]),
([3], [3]),
([2, 2, 3, 3], [2, 1, 2, 3]),
([2, 3, 2], [2, 3, 2]),
([4, 0, 4], [3, 2, 2])]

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

end J9d575285c97a256762c9
namespace J865d84dca83ee9c1c066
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
([3, 2], [3, 2]),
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

end J865d84dca83ee9c1c066
