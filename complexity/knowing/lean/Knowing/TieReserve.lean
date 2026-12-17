import Knowing.ProbePrices
import Mathlib.Algebra.Order.BigOperators.Group.LocallyFinite

/-! # Reserve for three tied differences under adaptive probes -/

noncomputable section
namespace Knowing.Unnamed
open Finset
open scoped Classical

namespace SwapCode

def factor (n k j : ℕ) : ℝ := 1 + (2:ℝ)^(k+j+6) / 2^n
def reserve (n k j t : ℕ) : ℝ :=
  (∏ i ∈ Ico j k, factor n k i) / 2^(t*(k+1-j))

theorem reserve_nonneg (n k j t : ℕ) : 0 ≤ reserve n k j t := by
  unfold reserve factor
  apply div_nonneg _ (by positivity)
  exact prod_nonneg (by intro i hi; positivity)

theorem last_step (n k t : ℕ) : reserve n k k t = 1 / 2^t := by
  simp [reserve]

theorem finished (n k t : ℕ) : reserve n k (k+1) t = 1 := by
  simp [reserve]

theorem lowered (n k j t : ℕ) :
    reserve n k j (t-1) ≤ 2^(k+1-j) * reserve n k j t := by
  have bound : (2:ℝ)^(t*(k+1-j)) ≤ 2^(k+1-j)*2^((t-1)*(k+1-j)) := by
    rw [← pow_add,Nat.add_comm (k+1-j),← Nat.succ_mul]
    exact pow_le_pow_right₀ (by norm_num) (Nat.mul_le_mul_right _ (by omega))
  unfold reserve
  rw [← mul_div_assoc,div_le_div_iff₀ (by positivity) (by positivity),
      mul_comm ((2:ℝ)^(k+1-j)),mul_assoc]
  exact mul_le_mul_of_nonneg_left bound (prod_nonneg (by intro i _; unfold factor; positivity))

theorem reserve_step (n k j t : ℕ) (early : j < k) (small : t ≤ 3) :
    reserve n k (j+1) t / 2^t + 2^(2*j+t) / 2^n * reserve n k (j+1) (t-1)
      ≤ reserve n k j t := by
  have h : reserve n k j t = reserve n k (j+1) t / 2^t * factor n k j := by
    unfold reserve
    rw [prod_eq_prod_Ico_succ_bot early,
      show t*(k+1-j) = t*(k+1-(j+1))+t by rw [← Nat.mul_succ]; congr 1; omega,
      pow_add]
    ring
  have fee : (2:ℝ)^(2*j+t) * 2^(k+1-(j+1)) * 2^t ≤ 2^(k+j+6) := by
    rw [←pow_add,←pow_add]
    exact pow_le_pow_right₀ (by norm_num) (by omega)
  rw [h,factor,mul_add,mul_one]
  apply add_le_add le_rfl
  apply (mul_le_mul_of_nonneg_left (lowered n k (j+1) t) (by positivity :
    0 ≤ (2:ℝ)^(2*j+t)/2^n)).trans
  have hn := reserve_nonneg n k (j+1) t
  field_simp
  nlinarith only [mul_le_mul_of_nonneg_right fee hn]

/-- A full level can pay the two additive counts at all its children. -/
theorem pay_step (n k j t : ℕ) (early : j < k) (small : t ≤ 3)
    {p q : ℝ} (tied : p ≤ 1 / 2^t) (risk : q ≤ 2^(2*j+t) / 2^n) :
    p * reserve n k (j+1) t + q * reserve n k (j+1) (t-1) ≤ reserve n k j t := by
  apply le_trans _ (reserve_step n k j t early small)
  rw [div_eq_inv_mul]
  apply add_le_add
  · exact mul_le_mul_of_nonneg_right (by simpa using tied) (reserve_nonneg ..)
  · exact mul_le_mul_of_nonneg_right risk (reserve_nonneg ..)

end SwapCode

end Knowing.Unnamed
