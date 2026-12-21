import Mathlib.Analysis.SpecialFunctions.Exp
import Mathlib.Analysis.Complex.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring

noncomputable section
namespace QuietHold
open Real
set_option autoImplicit false

/-- Losses in two scans are within fractions a and b of a common scale L. -/
lemma upper (a b x y L : ℝ) (ha : 0 ≤ a) (hb : 0 ≤ b) (small : a<1)
    (hx : (1-a)*L≤x) (hy : y≤(1+b)*L) :
    exp (-x) - exp (-y) ≤ (a+b)/(exp 1*(1-a)) := by
  have hx' := exp_le_exp.mpr (neg_le_neg hx)
  have hy' := exp_le_exp.mpr (neg_le_neg hy)
  apply le_trans (sub_le_sub hx' hy')
  let t := (1-a)*L
  have h : exp (-t) - exp (-((1+b)*L)) ≤ exp (-t)*((a+b)*L) := by
    rw [show -((1+b)*L) = -t + -((a+b)*L) by unfold t; ring, exp_add]
    nlinarith [mul_le_mul_of_nonneg_left (add_one_le_exp (-((a+b)*L))) (exp_pos (-t)).le]
  refine h.trans ?_
  have h1 : t ≤ exp (t-1) := by linarith [add_one_le_exp (t-1)]
  have h2 := mul_le_mul_of_nonneg_left h1 (exp_pos (-t)).le
  rw [← exp_add, show -t+(t-1)= -1 by ring,exp_neg 1] at h2
  have h3 := mul_le_mul_of_nonneg_right h2 (add_nonneg ha hb)
  apply (le_div_iff₀ (mul_pos (exp_pos _) (sub_pos.mpr small))).mpr
  have h4 := mul_le_mul_of_nonneg_right h3 (exp_pos 1).le
  rw [show (exp 1)⁻¹*(a+b)*exp 1=a+b by field_simp] at h4
  dsimp [t] at *
  linarith

lemma bound (a b x y L : ℝ) (hb : 0≤b) (hba : b≤a) (small : a<1)
    (hx : |x-L|≤a*L) (hy : |y-L|≤b*L) :
    |exp (-x)-exp (-y)| ≤ (a+b)/(exp 1*(1-a)) := by
  have ha := hb.trans hba
  rw [abs_le] at hx hy ⊢
  constructor
  · have h := upper b a y x L hb ha (hba.trans_lt small) (by linarith) (by linarith)
    rw [add_comm b a] at h
    have := div_le_div_of_nonneg_left (add_nonneg ha hb)
      (mul_pos (exp_pos 1) (sub_pos.mpr small)) (mul_le_mul_of_nonneg_left (sub_le_sub_left hba 1) (exp_pos 1).le)
    linarith
  exact upper a b x y L ha hb small (by linarith) (by linarith)

/-- A fixed mixture may include different masses and different offsets
of the fringe. Each amplitude is weighted by the number of participating
atoms divided by the total, with any fixed losses included in its size. -/
theorem mixture {ι : Type*} (s : Finset ι) (w : ι → ℂ) (x y L : ι → ℝ) (a b : ℝ)
    (hw : ∑ i ∈ s, ‖w i‖ ≤ 1) (hb : 0≤b) (hba : b≤a) (small : a<1)
    (hx : ∀ i ∈ s, |x i-L i|≤a*L i) (hy : ∀ i ∈ s, |y i-L i|≤b*L i) :
    |‖∑ i ∈ s, w i * (exp (-x i):ℂ)‖ - ‖∑ i ∈ s, w i * (exp (-y i):ℂ)‖| ≤
    (a+b)/(exp 1*(1-a)) := by
  let u := (a+b)/(exp 1*(1-a))
  apply le_trans (abs_norm_sub_norm_le _ _)
  rw [← Finset.sum_sub_distrib]
  apply le_trans (norm_sum_le _ _)
  calc
    _ ≤ ∑ i ∈ s, ‖w i‖ * u := by
      apply Finset.sum_le_sum
      intro i hi
      rw [← mul_sub, norm_mul, ← Complex.ofReal_sub, Complex.norm_real, Real.norm_eq_abs]
      exact mul_le_mul_of_nonneg_left
        (bound a b _ _ _ hb hba small (hx i hi) (hy i hi)) (norm_nonneg _)
    _ ≤ u := by
      rw [← Finset.sum_mul]
      have hu : 0≤u := div_nonneg (add_nonneg (hb.trans hba) hb)
        (mul_nonneg (exp_pos 1).le (sub_nonneg.mpr small.le))
      exact (mul_le_mul_of_nonneg_right hw hu).trans_eq (one_mul u)

end QuietHold
