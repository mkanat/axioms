import Knowing.AdviceCoordinates

/-! # Rotating both the advice and the readout in a prediction experiment -/

noncomputable section
namespace Knowing.MarkedOracle
open Finset
open scoped Classical

namespace Advice
open Matrix

variable {W I : Type} [Fintype I]

def shrink (A : Matrix I I ℝ) :=
  ∀ y, (A *ᵥ y) ⬝ᵥ (A *ᵥ y) ≤ y ⬝ᵥ y

def readout (P : Matrix W I ℝ) (A : Matrix I I ℝ) (w : W) :=
  (P * A * Pᵀ) w w

variable [DecidableEq I] {A U : Matrix I I ℝ}

theorem keep (h : Uᵀ * U = 1) (y : I → ℝ) :
    (U *ᵥ y) ⬝ᵥ (U *ᵥ y) = y ⬝ᵥ y := by
  rw [←dotProduct_transpose_mulVec U y (U *ᵥ y),mulVec_mulVec,h,one_mulVec]

theorem rotate (left : Uᵀ * U = 1) (right : U * Uᵀ = 1)
    (ok : shrink A) : shrink (Uᵀ * A * U) := by
  intro y
  simp only [←mulVec_mulVec]
  rw [keep (U:=Uᵀ) (by rw [transpose_transpose,right])]
  exact (ok _).trans_eq (keep left y)

theorem columns (ok : shrink A) (j : I) : ∑ i, (A i j)^2 ≤ 1 := by
  have h := ok (Pi.single j 1)
  rw [mulVec_single_one,dotProduct_single_one,Pi.single_eq_same] at h
  simpa [sq,dotProduct,col] using h

theorem costs (left : Uᵀ * U = 1) (right : U * Uᵀ = 1)
    (sym : Aᵀ = A) (ok : shrink A) : bounded (Uᵀ * A * U) := by
  have both := columns (rotate left right ok)
  refine ⟨?_,both⟩
  have s : (Uᵀ * A * U)ᵀ = Uᵀ * A * U := by
    simp only [transpose_mul,transpose_transpose,sym,Matrix.mul_assoc]
  intro i
  have t : ∀ j, (Uᵀ * A * U) i j = (Uᵀ * A * U) j i := fun j =>
    congrArg (fun M : Matrix I I ℝ => M j i) s
  simp_rw [t]
  exact both i

theorem moved (P : Matrix W I ℝ) (A : Matrix I I ℝ) (right : U * Uᵀ = 1) (w : W) :
    readout (P*U) (Uᵀ*A*U) w = readout P A w := by
  have one (Y : Matrix W I ℝ) : Y * U * Uᵀ = Y := by rw [Matrix.mul_assoc,right,Matrix.mul_one]
  simp only [readout,transpose_mul,←Matrix.mul_assoc,one]

theorem moved_norm (P : Matrix W I ℝ) (right : U * Uᵀ = 1) (w : W) :
    ∑ i, ((P*U) w i)^2 = ∑ i, (P w i)^2 := by
  have eq : P * U * (P * U)ᵀ = P * Pᵀ := by
    rw [transpose_mul,←Matrix.mul_assoc,Matrix.mul_assoc P U Uᵀ,right,Matrix.mul_one]
  simpa only [Matrix.mul_apply,transpose_apply,sq] using
    congrArg (fun M : Matrix W W ℝ => M w w) eq

end Advice

end Knowing.MarkedOracle
