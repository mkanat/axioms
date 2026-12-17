import Knowing.SparseDimension

/-! # Storage left for new labels at each internal node -/

noncomputable section
namespace Knowing.Capacity
open Finset
open scoped Classical

/-- With h levels left, reserve a part of the nominal capacity for ancestors. -/
def room (h k : ℕ) := k - k/(h+1)

/-- At remaining height h and remaining allowance k+1, going right pays
for every address at this node. -/
def allowance (h k : ℕ) := (k/h+1) - (k+1)/(h+1)
def gain (h k : ℕ) := Nat.log 2 (allowance h k)

variable {h k : ℕ}

theorem enough_addresses (pos : 0 < h) (k : ℕ) :
    (k+1)/(h+1) ≤ k/h := by
  apply (Nat.le_div_iff_mul_le pos).mpr
  let m := (k+1)/(h+1)
  have hm : m*h+m ≤ k+1 := by rw [← Nat.mul_succ]; exact Nat.div_mul_le_self ..
  by_cases e : m = 0
  · change m*h ≤ k
    simp [e]
  change m*h ≤ k
  have hm' := Nat.add_le_add_left (Nat.one_le_iff_ne_zero.mpr e) (m*h)
  exact Nat.le_of_succ_le_succ (hm'.trans hm)

theorem allowance_pos (pos : 0 < h) (k : ℕ) : 0 < allowance h k :=
  Nat.sub_pos_of_lt (Nat.lt_succ_of_le (enough_addresses pos k))

theorem room_left (h k : ℕ) : room h k ≤ room (h+1) k :=
  Nat.sub_le_sub_left (Nat.div_le_div_left (by omega) (by omega)) _

theorem room_right (h k : ℕ) :
    room h k + 2^gain (h+1) k ≤ room (h+1) (k+1) := by
  have a : 2^gain (h+1) k ≤ allowance (h+1) k :=
    Nat.pow_log_le_self 2 (ne_of_gt (allowance_pos (by omega) _))
  have b := Nat.div_le_self k (h+1)
  have c := enough_addresses (show 0 < h+1 by omega) k
  unfold allowance at a
  unfold room
  omega

theorem allowance_mul (pos : 0 < h) (k : ℕ) : k+1 ≤ h*(h+1)*allowance h k := by
  have old := enough_addresses pos k
  have u : (k/h+1)*h ≥ k+1 := Nat.succ_le_of_lt ((Nat.div_lt_iff_lt_mul pos).mp (Nat.lt_succ_self _))
  have v := Nat.div_mul_le_self (k+1) (h+1)
  have e : allowance h k + (k+1)/(h+1) = k/h + 1 := by unfold allowance; omega
  rw [← e] at u
  have x := Nat.mul_le_mul_right (h+1) u
  have y := Nat.mul_le_mul_right h v
  nlinarith

theorem loss (pos : 0 < h) (k : ℕ) : bits (k+1) ≤ gain h k + (2*h+1) := by
  apply Nat.clog_le_of_le_pow
  have a : allowance h k < 2^(gain h k+1) := Nat.lt_pow_succ_log_self (by decide) _
  have b : h+1 ≤ 2^h := Nat.lt_pow_self (by decide : 1<2)
  have c : h*(h+1) ≤ 2^(2*h) := by
    rw [two_mul,pow_add]
    exact Nat.mul_le_mul (le_trans (Nat.le_succ _) b) b
  apply Nat.succ_le_of_lt
  rw [show gain h k + (2*h+1) = 2*h+(gain h k+1) by omega,pow_add]
  exact (allowance_mul pos k).trans_lt ((Nat.mul_le_mul_right _ c).trans_lt
    (Nat.mul_lt_mul_of_pos_left a (by positivity)))

end Knowing.Capacity
