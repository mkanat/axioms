import Knowing.LocalTransfer
import Knowing.SplitHeight

/-! # The tradeoff between size and fan-in for one fixed family -/

noncomputable section
namespace Knowing.Packing.Local
open Knowing.Packing.Smaller
open Finset
open scoped Classical

variable {l k s : ℕ} {p q : ℝ}

theorem size_conflict (gap : 1 ≤ 3*(p-q)) :
    ¬ (2:ℝ)^(4*digits s)*(p-q) ≤ 3*s+2 := by
  have d := digits_pos s
  have high : 9*s+6 < 2^(4*digits s) := by
    apply lt_of_lt_of_le _ (Nat.pow_le_pow_right (by decide)
      (show 4+digits s ≤ 4*digits s by omega))
    rw [pow_add]
    have := digits_limit s
    omega
  have r : 9*(s:ℝ)+6 < (2:ℝ)^(4*digits s) := by exact_mod_cast high
  have b := mul_le_mul_of_nonneg_left gap (by positivity : 0 ≤ (2:ℝ)^(4*digits s))
  intro h
  linarith only [h,b,r]

theorem table_price (big : 10 ≤ l) (gap : 1 ≤ 3*(p-q)) (solve : onTable l k s p q) :
    l^2 < 2^15 * digits s * (l+k) := by
  by_contra! h
  have hp := digits_pos s
  exact size_conflict gap (table_gap big (by omega : 0 < 4*digits s)
    (by unfold Capacity; linarith only [h]) solve)

def length (s k : ℕ) := 2^16*(digits s + (Nat.sqrt (k*digits s)+1))
def sizeTerm (s k : ℕ) := digits s * (digits s+k)

theorem length_large (s k : ℕ) : 10 ≤ length s k := by
  unfold length
  omega

theorem length_capacity (s k : ℕ) : Capacity (length s k) k (4*digits s) := by
  have a : 2^16 * digits s ≤ length s k := by unfold length; omega
  have b : 2^16 * (Nat.sqrt (k*digits s)+1) ≤ length s k := by unfold length; omega
  have u : 2^16*(k*digits s) ≤ (length s k)^2 := by
    apply (Nat.mul_le_mul_left _ (Nat.lt_succ_sqrt' _).le).trans
    apply le_trans _ (Nat.pow_le_pow_left b 2)
    rw [mul_pow (2^16)]
    exact Nat.mul_le_mul_right _ (by decide)
  unfold Capacity
  linarith only [u,Nat.mul_le_mul_right (length s k) a]

theorem length_upper (s k : ℕ) : (length s k)^2 ≤ 2^36 * sizeTerm s k := by
  have sq := Nat.sqrt_le' (k*digits s)
  let a := digits s
  let b := Nat.sqrt (k*digits s)
  have e : (a+(b+1))^2 ≤ 16*(a*(a+k)) := by
    have da : 2 ≤ a := digits_pos s
    have db : b^2 ≤ k*a := sq
    rcases le_total a b with h|h
    · apply (Nat.pow_le_pow_left (by omega : a+(b+1) ≤ 3*b) 2).trans
      nlinarith
    apply (Nat.pow_le_pow_left (by omega : a+(b+1) ≤ 3*a) 2).trans
    nlinarith
  unfold length sizeTerm
  rw [mul_pow]
  exact (Nat.mul_le_mul_left _ e).trans_eq (by rw [← mul_assoc]; rfl)

end Knowing.Packing.Local
