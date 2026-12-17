import Knowing.AdviceMoments

/-! # Sign observables for binary measurements with mixed-state advice -/

noncomputable section
namespace Knowing.AffineAdvice
open Finset
open Matrix
open scoped Classical ComplexOrder

variable {I : Type} [Fintype I] [DecidableEq I]

/-- The sign convention assigns +1 to output zero. -/
structure Readout (I : Type) [Fintype I] [DecidableEq I] where
  mat : Operator I
  sym : mat.IsHermitian
  contract : (1 - mat^2).PosSemidef

namespace Readout
variable (B : Readout I)

theorem energy : (B.mat^2).trace.re ≤ (Fintype.card I:ℝ) := by
  have h := (Complex.nonneg_iff.mp B.contract.trace_nonneg).1
  simpa [sub_nonneg] using h

theorem value (i : I) : (B.sym.eigenvalues i)^2 ≤ 1 := by
  let U : Operator I := B.sym.eigenvectorUnitary
  have eq : star U * B.mat * U = diagonal (RCLike.ofReal ∘ B.sym.eigenvalues) :=
    by
      have e := B.sym.conjStarAlgAut_star_eigenvectorUnitary
      rw [Unitary.conjStarAlgAut_star_apply] at e
      exact e
  have l : star U * U = 1 := Unitary.coe_star_mul_self _
  have r : U * star U = 1 := Unitary.coe_mul_star_self _
  have step : (star U * B.mat * U)^2 = star U * B.mat^2 * U := by
    rw [sq, sq]
    calc
      _ = star U * B.mat * (U * star U) * (B.mat * U) := by simp only [Matrix.mul_assoc]
      _ = _ := by rw [r,mul_one]; simp only [Matrix.mul_assoc]
  have p : (1 - (diagonal (RCLike.ofReal ∘ B.sym.eigenvalues) : Operator I)^2).PosSemidef := by
    have h : (star U * (1 - B.mat^2) * U).PosSemidef :=
      B.contract.conjTranspose_mul_mul_same U
    rw [←eq,step]
    rwa [Matrix.mul_sub,Matrix.sub_mul,mul_one,l] at h
  have h := (Complex.nonneg_iff.mp (p.diag_nonneg (i:=i))).1
  simpa [diagonal_pow,←Complex.ofReal_pow,sub_nonneg] using h

/-- The probability of a correct answer if the desired bit is y. -/
def success (R : Operator I) (y : Bool) := (1 + sign y * expect B.mat R) / 2

theorem bias_bound {R : Operator I} (s : State R) (y : Bool) :
    sign y * expect B.mat R ≤ 1 := by
  apply signed_le B.sym s
  intro i
  cases y <;> simp [sign] <;> nlinarith only [B.value i]

theorem valid {R : Operator I} (s : State R) (y : Bool) :
    0 ≤ B.success R y ∧ B.success R y ≤ 1 := by
  have pos := B.bias_bound s (!y)
  have neg := B.bias_bound s y
  have h : sign (!y) = -sign y := by cases y <;> norm_num [sign]
  rw [h] at pos
  unfold success
  constructor <;> linarith

end Readout

end Knowing.AffineAdvice
