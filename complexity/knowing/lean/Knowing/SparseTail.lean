import Knowing.AdaptiveCharges
import Mathlib.Analysis.Complex.ExponentialBounds

/-! # The explicit sparse simulation error probability -/

noncomputable section
namespace Knowing.SparseQueries
open Finset
open scoped Classical

variable {R C : Type} [Fintype R] [DecidableEq R] [Fintype C] [DecidableEq C]
    {D N b T : ℝ} {P : R → Finset C} {k : ℕ} {B : Finset (R → C)}

/-- The estimate uses the same cap across both sweeps. D counts the
mass in cap units. No bound on the number of rows is needed. -/
theorem sparse_tail (hn : 0 < N) (hb : 0 < b) (ht : 0 < T)
    (load : D*b ≤ 12*k*T^2)
    (plan : Plan (2/N) k P (fun _ _ => 0) D B) :
    (B.card:ℝ) ≤ (66/(N*b/T^2))^k * ∏ i, ((P i).card:ℝ) := by
  let a := (N*b/T^2)/24
  have ha : 0 < a := by unfold a; positivity
  have coef : 2/N*a*D ≤ (k:ℝ)*1 := by
    unfold a
    field_simp
    linarith only [load]
  have exp : Real.exp (2/N*a*D) ≤ ((66/(N*b/T^2))*a)^k := by
    refine (Real.exp_le_exp.mpr coef).trans ?_
    rw [Real.exp_natCast_mul]
    apply pow_le_pow_left₀ (Real.exp_pos _).le
    rw [show 66/(N*b/T^2)*a = (11:ℝ)/4 by unfold a; field_simp; ring]
    linarith only [Real.exp_one_lt_d9]
  apply le_of_mul_le_mul_right _ (pow_pos ha k)
  calc
    _ ≤ (B.card:ℝ)*(1+a)^k :=
      mul_le_mul_of_nonneg_left (pow_le_pow_left₀ ha.le (by linarith) k) (Nat.cast_nonneg _)
    _ ≤ _ := (tail (by positivity) ha.le plan).trans
      ((mul_le_mul_of_nonneg_right exp (by positivity)).trans_eq
        (by rw [mul_pow]; ring))

end Knowing.SparseQueries
