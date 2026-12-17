import Knowing.QuantumAdvice
import Mathlib.Analysis.Matrix.Spectrum

/-! # Diagonalizing an arbitrary real advice ensemble -/

noncomputable section
namespace Knowing.MarkedOracle
open Finset
open scoped Classical

namespace Advice
open Matrix

variable {W I : Type} [Fintype W] [Fintype I] [DecidableEq I]

theorem axes (P : Matrix W I ℝ) :
    ∃ U : Matrix I I ℝ, Uᵀ * U = 1 ∧ U * Uᵀ = 1 ∧
      ∀ i j, i ≠ j → ∑ w, (P*U) w i * (P*U) w j = 0 := by
  have sym := isHermitian_conjTranspose_mul_self P
  let U : Matrix I I ℝ := sym.eigenvectorUnitary
  have ortho : star U * U = 1 := Unitary.coe_star_mul_self _
  have rev : U * star U = 1 := Unitary.coe_mul_star_self _
  have ht : star U = Uᵀ := by ext; simp [Matrix.star_apply]
  rw [ht] at ortho rev
  refine ⟨U,ortho,rev,?_⟩
  have d := sym.conjStarAlgAut_star_eigenvectorUnitary
  rw [Unitary.conjStarAlgAut_star_apply] at d
  change star U * (Pᴴ * P) * U = _ at d
  intro i j ne
  change ((P*U)ᵀ * (P*U)) i j = 0
  have e : (P*U)ᵀ * (P*U) = star U * (Pᴴ * P) * U := by
    rw [ht,transpose_mul]
    simp [Matrix.mul_assoc]
  rw [e,d,diagonal_apply_ne _ ne]

end Advice

namespace Advice
open Matrix

variable {W I : Type} [Fintype W] [Fintype I]

/-- Normalize the nonzero columns. All entries on a zero column vanish. -/
theorem normalize (P : Matrix W I ℝ) (norm : ∀ w, ∑ i, (P w i)^2 = 1)
    (orth : ∀ i j, i ≠ j → ∑ w, P w i * P w j = 0) :
    ∃ a : Frame W I, ∀ w i, a.state w i = P w i := by
  let s i := ∑ w, (P w i)^2
  have nn (i) : 0 ≤ s i := sum_nonneg fun _ _ => sq_nonneg _
  let u i := Real.sqrt (Real.sqrt (s i))
  let v w i := P w i / Real.sqrt (s i)
  have zero (i) (h : s i = 0) (w) : P w i = 0 := by
    have le : (P w i)^2 ≤ s i :=
      single_le_sum (f:=fun w => (P w i)^2) (fun _ _ => sq_nonneg _) (mem_univ w)
    nlinarith only [le,h]
  have eq (w i) : u i ^ 2 * v w i = P w i := by
    by_cases h : s i = 0
    · simp [v,zero _ h w]
    dsimp [u,v]
    rw [Real.sq_sqrt (Real.sqrt_nonneg _)]
    exact mul_div_cancel₀ _ (ne_of_gt (Real.sqrt_pos.mpr ((nn i).lt_of_ne (Ne.symm h))))
  refine ⟨⟨u,v,?_,?_⟩,eq⟩
  · intro w
    simp only [eq,norm]
  intro i j
  by_cases ne : i = j
  · subst j
    by_cases h : s i = 0
    · simp [v,u,h]
    have gt := (nn i).lt_of_ne (Ne.symm h)
    have pos : u i ≠ 0 := (Real.sqrt_pos.mpr (Real.sqrt_pos.mpr gt)).ne'
    simp only [v,↓reduceIte,pos,←sq,div_pow,←sum_div,Real.sq_sqrt (nn i)]
    exact div_self h
  simp only [v,ne,↓reduceIte,div_mul_div_comm,←sum_div,orth i j ne,zero_div]

end Advice

end Knowing.MarkedOracle
