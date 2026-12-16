import Knowing.MonotoneRate

/-! # Explicit parameters for row sampling -/

noncomputable section
namespace Knowing.Split
open Real

theorem hits_safe {p : ℝ} (hp : 0 ≤ p) (hp' : p ≤ 1/2) (w : ℕ) :
    exp (-(2*w*p^2)) ≤ (1-p^2)^w := by
  have h : exp (-(2*p^2)) ≤ 1-p^2 := by
    have a := add_one_le_exp (2*p^2)
    have b : p^2 ≤ 1/2 := by nlinarith
    rw [exp_neg]
    apply (inv_le_iff_one_le_mul₀ (exp_pos _)).mpr
    have h₁ := mul_le_mul_of_nonneg_left a (by linarith : 0 ≤ 1-p^2)
    have h₂ := mul_nonneg (sq_nonneg p) (by linarith : 0 ≤ 1-2*p^2)
    nlinarith
  rw [show -(2*w*p^2) = (w:ℝ) * -(2*p^2) by ring, exp_times]
  exact pow_le_pow_left₀ (exp_pos _).le h w

def frequency (n t : ℕ) := 2*(t:ℝ)^2 / n

theorem frequency_ok {n t : ℕ} (ht : 8 ≤ t) (hn : 4*t^2 ≤ n) :
    0 < frequency n t ∧ frequency n t ≤ 1/2 := by
  have tpos : 0 < t := by omega
  have pos : (0:ℝ) < n := Nat.cast_pos.mpr (lt_of_lt_of_le (by positivity) hn)
  have le : 4*(t:ℝ)^2 ≤ n := by exact_mod_cast hn
  exact ⟨by unfold frequency; positivity, (div_le_iff₀ pos).mpr (by linarith)⟩

theorem too_small {n t : ℕ} (ht : 8 ≤ t) (hn : 4*t^2 ≤ n) :
    2^(t^2) * (1-frequency n t / 2)^ (n:ℕ) ≤ exp (-(t:ℝ))/2 := by
  let p := frequency n t
  have small : 0 ≤ 1 - p/2 := by have := (frequency_ok ht hn).2; unfold p; linarith
  have low : 1-p/2 ≤ exp (-p/2) := by linarith [add_one_le_exp (-p/2)]
  have pos : (0:ℝ) < n := by
    have tpos : 0 < t := by omega
    exact Nat.cast_pos.mpr (lt_of_lt_of_le (by positivity) hn)
  have cnt : (n:ℝ) * (-p/2) = -(t:ℝ)^2 := by unfold p frequency; field_simp
  have cost : exp ((↑(t^2) : ℝ) * log 2 + n * (-p/2)) ≤ exp (-t-1) := by
    rw [cnt, exp_le_exp]
    push_cast
    have atLeast : (8:ℝ) ≤ t := by exact_mod_cast ht
    have h := mul_le_mul_of_nonneg_left log_two_lt_d9.le (sq_nonneg (t:ℝ))
    nlinarith
  refine le_trans (mul_le_mul_of_nonneg_left (pow_le_pow_left₀ small low n)
    (by positivity : 0 ≤ (2:ℝ)^(t^2))) ?_
  rw [exp_add,exp_times,exp_log (by norm_num : (0:ℝ)<2),exp_times] at cost
  refine le_trans cost ?_
  rw [exp_sub]
  exact div_le_div_of_nonneg_left (exp_pos _).le (by norm_num) exp_one_gt_two.le

theorem useful_sample {n t w : ℕ} {c : ℝ} (ht : 8 ≤ t) (hn : 4*t^2 ≤ n)
    (hc : c ≤ 1) (budget : 8 * w * (t:ℝ)^3 ≤ c * n^2) :
    exp (-c*t)/2 ≤ hitRate n (t^2) w (frequency n t) := by
  have tpos : (0:ℝ) < t := by exact_mod_cast (show 0 < t by omega)
  have pos : (0:ℝ) < n := Nat.cast_pos.mpr (lt_of_lt_of_le
    (by have : 0 < t := (by omega); positivity) hn)
  obtain ⟨p,q⟩ := frequency_ok ht hn
  have h : exp (-c*t) ≤ (1-(frequency n t)^2)^w := by
    refine le_trans (exp_le_exp.mpr ?_) (hits_safe p.le q w)
    unfold frequency
    field_simp
    nlinarith [mul_le_mul_of_nonneg_right budget tpos.le]
  have e : exp (-(t:ℝ)) ≤ exp (-c*t) :=
    exp_le_exp.mpr (by nlinarith)
  rw [hitRate]
  linarith [too_small ht hn]

end Knowing.Split
