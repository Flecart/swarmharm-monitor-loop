theorem two_batches_fit : (4 : Nat) / 2 + (if 4 % 2 = 0 then 0 else 1) ≤ 2 := by decide
