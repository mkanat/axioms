import Knowing.ClauseSurvival

/-! # A leading one-half in the exponent for short proof search -/

noncomputable section
namespace Knowing.RowSearch
open Finset
open scoped Classical

variable {n q m l : ℕ}

theorem space_for_risk (large : 2 ≤ n) (eq : 2*l + 4*n ≤ q) (le : 2*n ≤ l) :
    2*n+1 + (q*(l-2*n) + (q + (2*n+1)*l)) + n*n ≤ q*l := by
  have split := Nat.sub_add_cancel le
  have add := congrArg (q * ·) split
  rw [mul_add] at add
  nlinarith [Nat.mul_le_mul_right l large]

theorem risk_all (large : 2 ≤ n) (eq : 2*l + 4*n ≤ q) (le : 2*n ≤ l)
    (few : m ≤ 2^(q*(l-2*n))) :
    (2:ℝ)^(2*n+1) * risk m (2^q) q (2^(2*n)) l ≤ 1/2^(n*n) := by
  have many : (m:ℝ) ≤ 2^(q*(l-2*n)) := by exact_mod_cast few
  unfold risk loss
  push_cast
  rw [← two_mul,← pow_succ']
  apply le_trans (mul_le_mul_of_nonneg_left (mul_le_mul_of_nonneg_right many
    (by positivity)) (by positivity))
  rw [div_pow,← pow_mul,← pow_mul,← mul_div_assoc,← mul_div_assoc,← mul_div_assoc,
    div_le_div_iff₀ (by positivity) (by positivity),one_mul,← pow_add,← pow_add,← pow_add,
    ← pow_add]
  exact pow_le_pow_right₀ (by norm_num) (space_for_risk large eq le)

theorem sum_cap {r t : ℕ} (small : risk m r q t l ≤ 1) :
    sum_risk m r q t l ≤ ((t+t:ℕ):ℝ) * risk m r q t l := by
  have pos : 0 ≤ risk m r q t l := by unfold risk loss; positivity
  unfold sum_risk
  calc
    _ ≤ ∑ _ ∈ Icc 1 (t+t), risk m r q t l :=
      sum_le_sum fun i hi => (pow_le_pow_of_le_one pos small (mem_Icc.mp hi).1).trans_eq
        (pow_one _)
    _ = _ := by rw [sum_const,nsmul_eq_mul,Nat.card_Icc]; simp

theorem failure_cost (large : 2 ≤ n) (eq : 2*l + 4*n ≤ q) (le : 2*n ≤ l)
    (few : m ≤ 2^(q*(l-2*n))) :
    sum_risk m (2^q) q (2^(2*n)) l ≤ 1/2^(n*n) := by
  have total := risk_all large eq le few
  have zen : risk m (2^q) q (2^(2*n)) l ≤ 1 := by
    have mul := le_mul_of_one_le_left
      (by unfold risk loss; positivity : 0 ≤ risk m (2^q) q (2^(2*n)) l)
      (one_le_pow₀ (by norm_num : (1:ℝ) ≤ 2) (n:=2*n+1))
    exact (mul.trans total).trans (div_le_self (by norm_num) (one_le_pow₀ (by norm_num)))
  apply (sum_cap zen).trans
  push_cast
  rwa [← two_mul,← pow_succ']

end Knowing.RowSearch
