import Knowing.AdaptivelyRead

/-! # Every sufficiently wide line is very likely to be satisfied -/

noncomputable section
namespace Knowing.RowSearch
open Finset
open scoped Classical

theorem halve (d : ℕ) : miss d ^ (d+1) ≤ (1:ℝ)/2 := by
  have pos : 0 < (d:ℝ)+1 := by positivity
  have p : 0 < (1:ℝ)/(d+1) := by positivity
  have h := one_add_mul_le_pow (by linarith : (-2:ℝ) ≤ (1:ℝ)/(d+1)) (d+1)
  push_cast at h
  rw [mul_one_div,div_self pos.ne',show (1:ℝ)+1=2 by norm_num,
      show 1+1/((d:ℝ)+1)=(d+2:ℝ)/(d+1) by field_simp; ring] at h
  rw [miss,div_pow,le_div_iff₀ (by norm_num : (0:ℝ)<2),
      div_mul_eq_mul_div,div_le_iff₀ (by positivity),one_mul,mul_comm]
  exact (le_div_iff₀ (by positivity)).mp (by rwa [div_pow] at h)

theorem miss_budget {n : ℕ} (large : 2 ≤ n) :
    (2:ℝ)^(n*n) * miss (2^n) ^ (2^(2*n)*(2*n)) ≤ 1/4 := by
  let d := 2^n
  have power : (d+1)*(n*n+2) ≤ 2^(2*n)*(2*n) := by
    have growth : n+1 ≤ d := Nat.lt_two_pow_self
    rw [two_mul,pow_add]
    calc
      _ ≤ (d+d) * (n*d) := by
        exact Nat.mul_le_mul (by omega) (by nlinarith)
      _ = _ := by unfold d; ring
  have low : 0 ≤ miss d := by unfold miss; positivity
  have high : miss d ≤ 1 := (div_le_one (by positivity : (0:ℝ)<d+2)).mpr (by linarith)
  calc
    _ ≤ (2:ℝ)^(n*n) * (miss d ^ (d+1))^(n*n+2) := by
      rw [← pow_mul]
      exact mul_le_mul_of_nonneg_left (pow_le_pow_of_le_one low high power) (by positivity)
    _ ≤ (2:ℝ)^(n*n) * (1/2)^(n*n+2) := by
      exact mul_le_mul_of_nonneg_left (pow_le_pow_left₀ (pow_nonneg low _) (halve d) _)
        (by positivity)
    _ = _ := by rw [pow_add,div_pow,one_pow]; field_simp; ring

theorem row_budget {n q : ℕ} (room : q+2*n+2 ≤ n*n) :
    (2:ℝ)^(n*n) * (2^q * rate (2^n)^(2*n)) ≤ 1/4 := by
  have bd : rate (2^n) ≤ (2:ℝ)/2^n := by
    unfold rate
    push_cast
    gcongr
    linarith
  calc
    _ ≤ (2:ℝ)^(n*n) * (2^q * (2/2^n)^(2*n)) := by
      apply mul_le_mul_of_nonneg_left _ (by positivity)
      apply mul_le_mul_of_nonneg_left _ (by positivity)
      exact pow_le_pow_left₀ (by unfold rate; positivity) bd _
    _ ≤ 1/4 := by
      rw [div_pow,← pow_mul,← mul_div_assoc,← mul_div_assoc,← pow_add,← pow_add,
          show (4:ℝ)=2^2 by norm_num,div_le_div_iff₀ (by positivity) (by positivity),
          one_mul,← pow_add]
      exact pow_le_pow_right₀ (by norm_num) (by nlinarith)

theorem within {n q L : ℕ} (large : 2 ≤ n) (room : q+2*n+2 ≤ n*n)
    (short : L ≤ 2^(n*n)) :
    (L:ℝ) * (2^q * rate (2^n)^(2*n) + miss (2^n) ^ (2^(2*n)*(2*n))) < 1 := by
  apply lt_of_le_of_lt (mul_le_mul_of_nonneg_right
    (show (L:ℝ) ≤ 2^(n*n) by exact_mod_cast short) (by unfold rate miss; positivity))
  rw [mul_add]
  exact (add_le_add (row_budget room) (miss_budget large)).trans_lt (by norm_num)

end Knowing.RowSearch
