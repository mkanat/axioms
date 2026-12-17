import Knowing.PaletteSplit

/-! # Scaling both endpoints of an integer code interval -/

noncomputable section
namespace Knowing.GraphCode
open Finset
open scoped Classical

namespace Window

/-- Forward coding. Scaling and rounding both endpoints down keeps
every member of a list whose size is bounded above by the real width. -/
theorem fits {d n w m : ℕ} (a : ℕ) (hd : 0 < d) (room : m*d ≤ w*n) :
    a*n/d + m ≤ (a+w)*n/d := by
  rw [Nat.le_div_iff_mul_le hd,add_mul,add_mul]
  exact Nat.add_le_add (Nat.div_mul_le_self _ _) room

/-- Reverse coding. A list with at least the real width has an element
for every requested integer, including rounding at the left endpoint. -/
theorem supplies {d n w m : ℕ} (a : ℕ) (hd : 0 < d) (room : w*n ≤ m*d) :
    (a+w)*n/d ≤ a*n/d + m := by
  apply Nat.le_of_lt_succ
  rw [Nat.div_lt_iff_lt_mul hd,add_mul, ← Nat.succ_add,add_mul]
  exact Nat.add_lt_add_of_lt_of_le ((Nat.div_lt_iff_lt_mul hd).mp (Nat.lt_succ_self _)) room

/-- Locate a code in the original partition without traversing empty leaves. -/
theorem read {d n : ℕ} (a y : ℕ) (hd : 0 < d) (hn : 0 < n) :
    a*n/d ≤ y ↔ a ≤ ((y+1)*d-1)/n := by
  rw [Nat.le_div_iff_mul_le hn,← Nat.lt_succ_iff,Nat.div_lt_iff_lt_mul hd]
  rw [Nat.succ_eq_add_one]
  have pos : 0 < (y+1)*d := by positivity
  omega

theorem in_window {d n : ℕ} (a b y : ℕ) (hd : 0 < d) (hn : 0 < n) :
    a*n/d ≤ y ∧ y < b*n/d ↔ a ≤ ((y+1)*d-1)/n ∧ ((y+1)*d-1)/n < b := by
  rw [read a y hd hn, ← not_le,read b y hd hn,not_le]

end Window

end Knowing.GraphCode
