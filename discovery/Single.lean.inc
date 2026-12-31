-- An obstruction to identifying every configuration with a single short test.
namespace Experiment
def collision (xs : List Nat) : Bool :=
  observe 3 false false xs == observe 4 false false xs ||
  observe 4 false false xs == observe 4 true false xs

def allShort : Nat → Nat → List Nat → Bool
  | 0, _, p => collision p
  | n+1, k, p => collision p && allShort n k (p ++ [0]) &&
                             allShort n (k+1) (p ++ [k])

theorem allShort_sound (n k : Nat) (p xs : List Nat)
    (test : legal k xs) (len : xs.length ≤ n) (ok : allShort n k p = true) :
    collision (p ++ xs) = true := by
  induction n generalizing p k xs with
  | zero =>
    have : xs = [] := by simpa using len
    simpa [this,allShort] using ok
  | succ n ih =>
    simp only [allShort, Bool.and_eq_true] at ok
    cases xs with
    | nil => simpa using ok.1.1
    | cons x rest =>
      simp only [List.length_cons, Nat.succ_le_succ_iff] at len
      rcases (show (x = 0 ∧ legal k rest) ∨ (x = k ∧ legal (k+1) rest) from test) with h | h
      · simpa [h.1] using ih _ _ _ h.2 len ok.1.2
      · simpa [h.1] using ih _ _ _ h.2 len ok.2

theorem short_collision (xs : List Nat) (test : legal 1 xs) (len : xs.length ≤ 8) :
    observe 3 false false xs = observe 4 false false xs ∨
    observe 4 false false xs = observe 4 true false xs := by
  have h := allShort_sound 8 1 [] xs test len (by decide)
  simpa [collision] using h
end Experiment
