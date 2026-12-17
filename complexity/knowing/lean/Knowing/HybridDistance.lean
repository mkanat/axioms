import Knowing.AdviceAgreement
import Mathlib.Analysis.Real.Sqrt

/-! # Real amplitudes, changed oracle entries and the final bit -/

noncomputable section
namespace Knowing.MarkedOracle
open Finset
open scoped Classical

namespace Hybrid

variable {J : Type} [Fintype J]

def mass (v : J → ℝ) (S : Finset J) := ∑ i ∈ S, (v i)^2

def gap (x y : J → ℝ) := Real.sqrt (∑ i, (x i - y i)^2)

theorem gap_sq (x y : J → ℝ) : gap x y ^ 2 = ∑ i, (x i - y i)^2 :=
  Real.sq_sqrt (sum_nonneg fun _ _ => sq_nonneg _)

theorem nonneg (x y : J → ℝ) : 0 ≤ gap x y := Real.sqrt_nonneg _

theorem triangle (x y z : J → ℝ) : gap x z ≤ gap x y + gap y z := by
  let u i := x i - y i
  let v i := y i - z i
  have cs : (∑ i, u i * v i)^2 ≤ (gap x y * gap y z)^2 := by
    rw [mul_pow, gap_sq, gap_sq]
    exact sum_mul_sq_le_sq_mul_sq ..
  have mid : (∑ i, u i * v i) ≤ gap x y * gap y z := by
    nlinarith only [cs,mul_nonneg (nonneg x y) (nonneg y z)]
  have eq : gap x z ^ 2 =
      gap x y ^ 2 + gap y z ^ 2 + 2 * (∑ i, u i * v i) := by
    rw [gap_sq,gap_sq,gap_sq,mul_sum,← sum_add_distrib,← sum_add_distrib]
    exact sum_congr rfl fun i _ => by simp only [u,v]; ring
  nlinarith only [mid, eq,nonneg x y,nonneg y z]

/-- If the query permutation changes only on S, its action on the ideal
state changes the squared distance by at most four times its mass on S. -/
theorem swap (v : J → ℝ) (p : Equiv.Perm J) (S : Finset J)
    (fixed : ∀ i ∉ S, p i = i) :
    gap v (v ∘ p) ^ 2 ≤ 4 * mass v S := by
  have stay (i : J) (h : i ∈ S) : p i ∈ S := by
    by_contra a
    exact a ((p.injective (fixed _ a)).symm ▸ h)
  have same : S.image p = S := eq_of_subset_of_card_le
    (image_subset_iff.mpr stay) (by rw [card_image_of_injective _ p.injective])
  have move : (∑ i ∈ S, (v (p i))^2) = mass v S := by
    unfold mass
    conv_rhs => rw [← same,sum_image p.injective.injOn]
  have cut : ∑ i, (v i - v (p i))^2 = ∑ i ∈ S, (v i - v (p i))^2 := by
    symm
    apply sum_subset (subset_univ _)
    exact fun i _ h => by simp [fixed i h]
  rw [gap_sq]
  simp only [Function.comp_apply,cut]
  calc
    _ ≤ ∑ i ∈ S, (2*(v i)^2 + 2*(v (p i))^2) := by
      apply sum_le_sum
      exact fun i _ => by nlinarith only [sq_nonneg (v i + v (p i))]
    _ = _ := by rw [sum_add_distrib,← mul_sum,← mul_sum,move]; unfold mass; ring

/-- For a two-outcome measurement the acceptance probability is
the mass of a set of basis vectors. -/
theorem observe (v w : J → ℝ) (S : Finset J)
    (one : mass v univ = 1) (two : mass w univ = 1) :
    (mass v S - mass w S)^2 ≤ 4 * gap v w ^ 2 := by
  have norm (z : J → ℝ) : mass z S ≤ mass z univ :=
    sum_le_sum_of_subset_of_nonneg (subset_univ _) (fun _ _ _ => sq_nonneg _)
  have left : ∑ i ∈ S, (v i + w i)^2 ≤ 4 := by
    calc
      _ ≤ ∑ i ∈ S, (2*(v i)^2 + 2*(w i)^2) :=
        sum_le_sum fun i _ => by nlinarith only [sq_nonneg (v i - w i)]
      _ ≤ _ := by
        rw [sum_add_distrib,← mul_sum,← mul_sum]
        have a := (norm v).trans_eq one
        have b := (norm w).trans_eq two
        unfold mass at a b
        linarith only [a,b]
  have right : ∑ i ∈ S, (v i - w i)^2 ≤ gap v w ^ 2 := by
    rw [gap_sq]
    exact sum_le_sum_of_subset_of_nonneg (subset_univ _) (fun _ _ _ => sq_nonneg _)
  have eq : mass v S - mass w S = ∑ i ∈ S, (v i + w i)*(v i - w i) := by
    unfold mass
    rw [← sum_sub_distrib]
    exact sum_congr rfl fun i _ => by ring
  rw [eq]
  exact (sum_mul_sq_le_sq_mul_sq ..).trans
    (mul_le_mul left right (sum_nonneg fun _ _ => sq_nonneg _) (by norm_num))

end Hybrid

end Knowing.MarkedOracle
