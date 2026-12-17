import Knowing.SignProbability

/-! # Sum the gain of the sign rule over the entries of a matrix -/

noncomputable section
namespace Knowing.SpectralCode
open Finset
open scoped Classical

open Real

variable {V : Type*} [Fintype V]

def form (A : V → V → ℝ) (w : V → ℝ) : ℝ :=
  ∑ i, ∑ j, A i j * w i * w j

def square (w : V → ℝ) : ℝ := ∑ i, (w i)^2

def reward (A : V → V → ℝ) (w : V → ℝ) (c : ℝ) : ℝ :=
  ∑ i, ∑ j, log (weight (c * (A i j * w i * w j)))

private theorem one (a x y c : ℝ) (bounded : a^2 ≤ 1) :
    c * (a*x*y) - (c^2/2) * (x^2*y^2) ≤ log (weight (c * (a*x*y))) := by
  refine le_trans ?_ (gain _)
  have h := mul_le_mul_of_nonneg_right bounded (sq_nonneg (c*x*y))
  linarith

theorem aggregate {A : V → V → ℝ} (bounded : ∀ i j, (A i j)^2 ≤ 1)
    (w : V → ℝ) (c : ℝ) :
    c * form A w - (c^2/2) * (square w)^2 ≤ reward A w c := by
  unfold form square reward
  rw [sq (∑ i, (w i)^2), sum_mul]
  simp only [mul_sum,← sum_sub_distrib]
  exact sum_le_sum fun i _ => sum_le_sum fun j _ => one _ _ _ _ (bounded i j)

/-- For a symmetric signed matrix with zero diagonal the sum on the
right counts each edge twice. The left side is one quarter of the
squared Rayleigh quotient. -/
theorem price {A : V → V → ℝ} (bounded : ∀ i j, (A i j)^2 ≤ 1)
    {w : V → ℝ} (pos : 0 < square w) :
    (form A w / square w)^2/4 ≤ reward A w (form A w / (square w)^2) / 2 := by
  apply le_trans _ (div_le_div_of_nonneg_right (aggregate bounded w _) (by norm_num : (0:ℝ) ≤ 2))
  apply le_of_eq
  field_simp
  ring

end Knowing.SpectralCode
