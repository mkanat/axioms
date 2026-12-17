import Knowing.FactorMasks

/-! # The height of a ratio of two selected factorial products -/

noncomputable section
namespace Knowing.Unnamed
open Finset
open scoped Classical

namespace FactorMasks

variable {I Q : Type} [Fintype I] [DecidableEq I] [Fintype Q]

def dev (v : Q → I → ℝ) (d : I → ℝ) (r : Q → ℝ) (q : Q) (i : I) : ℝ :=
  v q i - r q * d i

omit [DecidableEq I] in
/-- Each interval count differs from its length times the density by at most one. -/
theorem energy (u v : I → ℝ) (lo : ∀ i, 0 ≤ u i) (hi : ∀ i, 0 ≤ v i)
    (err : ∀ i, |u i - v i| ≤ 1) :
    ∑ i, (u i - v i)^2 ≤ ∑ i, u i + ∑ i, v i := by
  rw [← sum_add_distrib]
  refine sum_le_sum fun i _ => ?_
  have h : |u i - v i| ≤ u i + v i := abs_le.mpr (by constructor <;> linarith [lo i,hi i])
  nlinarith [mul_le_mul_of_nonneg_left (err i) (abs_nonneg (u i-v i)),sq_abs (u i-v i)]

theorem signed (e : I → ℝ) (x : Finset I) :
    error e univ x = 2 * (∑ i ∈ x, e i) - ∑ i, e i := by
  unfold error
  have eq (i : I) : (if i ∈ x then e i else -e i) =
      2 * (if i ∈ x then e i else 0) - e i := by split <;> ring
  simp_rw [eq]
  rw [sum_sub_distrib,← mul_sum,← sum_filter,filter_mem_eq_inter,univ_inter]

def price (v : Q → I → ℝ) (w : Q → ℝ) (x y : Finset I) : ℝ :=
  ∑ q, w q * |(∑ i ∈ x, v q i) - ∑ i ∈ y, v q i|

theorem price_bound (v : Q → I → ℝ) (d : I → ℝ)
    (w r : Q → ℝ) (hw : ∀ q, 0 ≤ w q) (hr : ∀ q, 0 ≤ r q) (x y : Finset I) :
    2 * price v w x y ≤ cost (dev v d r) w x + cost (dev v d r) w y +
      2*|(∑ i ∈ x, d i) - ∑ i ∈ y, d i| * ∑ q, w q * r q := by
  let e := dev v d r
  unfold price cost
  rw [mul_sum,mul_sum,← sum_add_distrib,← sum_add_distrib]
  refine sum_le_sum fun q _ => ?_
  have identity : 2*((∑ i ∈ x, v q i) - ∑ i ∈ y, v q i) =
      error (e q) univ x - error (e q) univ y +
      2*((∑ i ∈ x, d i) - ∑ i ∈ y, d i)*r q := by
    rw [signed,signed]
    simp only [e,dev,sum_sub_distrib,← mul_sum]
    ring
  have h := abs_add_le (error (e q) univ x - error (e q) univ y)
    (2*((∑ i ∈ x, d i) - ∑ i ∈ y, d i)*r q)
  rw [← identity,abs_mul,abs_mul,abs_mul,abs_of_pos (by norm_num : (0:ℝ)<2),
    abs_of_nonneg (hr q)] at h
  have t := h.trans (add_le_add_left (abs_sub _ _) _)
  have z := mul_le_mul_of_nonneg_left t (hw q)
  unfold e at z
  linarith

/-- If two subsets have similar total length, their products cannot have small
valuation distance. Then there are at most twice as many subsets as bins. -/
theorem bins {T : Type} [Fintype T] (label : Finset I → T)
    (v : Q → I → ℝ) (d : I → ℝ) (w r b : Q → ℝ)
    (hw : ∀ q, 0 ≤ w q) (hr : ∀ q, 0 ≤ r q) (hb : ∀ q, 0 ≤ b q)
    (sq : ∀ q, ∑ i, (dev v d r q i)^2 ≤ (b q)^2)
    {A B : ℝ} (pos : 0 < A) (budget : ∑ q, w q * b q ≤ A)
    (width : ∀ x y, label x = label y → |(∑ i ∈ x, d i) - ∑ i ∈ y, d i| ≤ B)
    (far : ∀ x y, x ≠ y → label x = label y →
      2*A + B * ∑ q, w q * r q < price v w x y) :
    2^Fintype.card I ≤ 2 * Fintype.card T := by
  refine pack (dev v d r) w b hw hb sq A pos budget label ?_
  intro x y hx hy he
  by_contra diff
  have nonneg : 0 ≤ ∑ q, w q * r q := sum_nonneg fun q _ => mul_nonneg (hw q) (hr q)
  have size := mul_le_mul_of_nonneg_right (width x y he) nonneg
  linarith [price_bound v d w r hw hr x y,far x y diff he]

end FactorMasks

end Knowing.Unnamed
