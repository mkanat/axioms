import CslibFrontier.Computability.Communication.Forster

/-!
# How many orthogonal columns can share the same threshold inputs?

A different real linear form may be chosen for each column. Forster's
bound still limits their number to the square of the input dimension.
-/

noncomputable section
namespace Knowing.Batch
open Finset Matrix Cslib.Communication
open scoped Classical

variable {X Y I : Type} [Fintype X] [Fintype Y] [Fintype I]

/-- The weight vector may include a constant coordinate. Reversing its
signs gives the convention of Cslib (a negative score means true). -/
def Fits (U : X → I → ℝ) (bit : X → Bool) :=
  ∃ w : I → ℝ, ∀ x, 0 < (if bit x then -1 else 1 : ℝ) * (U x ⬝ᵥ w)

def Orthogonal (f : X → Y → Bool) :=
  ∀ a b : Y, a ≠ b → ∑ x, signMatrix ℝ f x a * signMatrix ℝ f x b = 0

omit [Fintype Y] in
theorem gram (f : X → Y → Bool) (ortho : Orthogonal f) :
    (signMatrix ℝ f)ᵀ * signMatrix ℝ f = (Fintype.card X : ℝ) • (1 : Matrix Y Y ℝ) := by
  ext a b
  rw [Matrix.mul_apply,Matrix.smul_apply,Matrix.one_apply]
  simp only [transpose_apply,smul_eq_mul]
  by_cases e : a = b
  · subst b
    have same (x : X) : signMatrix ℝ f x a * signMatrix ℝ f x a = 1 := by
      rw [signMatrix_apply]
      split <;> norm_num
    simp only [same]
    simp
  simp only [e,ite_false,mul_zero]
  exact ortho a b e

theorem columns [Nonempty X] (f : X → Y → Bool) (ortho : Orthogonal f)
    (U : X → I → ℝ) (fit : ∀ y, Fits U (fun x => f x y)) :
    Fintype.card Y ≤ Fintype.card I ^ 2 := by
  choose w hw using fit
  let A := Matrix.of U
  let B : Matrix I Y ℝ := Matrix.of (fun i y => w y i)
  have upper : signRank f ≤ Fintype.card I :=
    signRank_le_card_of_mul (U:=A) (V:=B) (fun x y => hw y x)
  let H := signMatrix ℝ f
  have length (q : Y → ℝ) : ∑ x, (H *ᵥ q) x ^ 2 =
      Fintype.card X * ∑ y, q y ^ 2 := by
    simp only [sq, ← dotProduct.eq_1]
    rw [dotProduct_mulVec, ← mulVec_transpose, mulVec_mulVec, gram f ortho, smul_mulVec,
      one_mulVec, smul_dotProduct, smul_eq_mul]
  have p : 0 < (Fintype.card X : ℝ) := by exact_mod_cast Fintype.card_pos
  have lower := mul_sqrt_card_mul_card_le_mul_signRank f H (μ:=1) (lam:=√(Fintype.card X))
    (fun x y => by simp only [H,signMatrix_apply]; split <;> norm_num)
    fun a b => by
      have h := Matrix.abs_sum_mul_le_sqrt_mul_sqrt H a b
      rw [length,Real.sqrt_mul p.le] at h
      linarith
  rw [one_mul,Real.sqrt_mul p.le] at lower
  have le := le_of_mul_le_mul_left lower (Real.sqrt_pos.mpr p)
  have bound := pow_le_pow_left₀ (Real.sqrt_nonneg _) le 2
  rw [Real.sq_sqrt (Nat.cast_nonneg _)] at bound
  exact le_trans (by exact_mod_cast bound : Fintype.card Y ≤ signRank f ^ 2)
    (Nat.pow_le_pow_left upper 2)

end Knowing.Batch
