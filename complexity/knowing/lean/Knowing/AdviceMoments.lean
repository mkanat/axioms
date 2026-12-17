import Knowing.AdviceBias

/-! # The trace test works on every mixed state over the complex numbers -/

noncomputable section
namespace Knowing.AffineAdvice
open Finset
open Matrix
open scoped Classical ComplexOrder

open Unitary

variable {I : Type} [Fintype I]

abbrev Operator (I : Type) := Matrix I I ℂ
def State (R : Operator I) := R.PosSemidef ∧ R.trace = 1
def expect (A R : Operator I) := (A * R).trace.re

variable [DecidableEq I] {A R : Operator I}

theorem moments (h : A.IsHermitian) (k : ℕ) :
    (A ^ k).trace.re = ∑ i, (h.eigenvalues i)^k := by
  conv_lhs =>
    rw [h.spectral_theorem,←map_pow,diagonal_pow,conjStarAlgAut_apply,
      trace_mul_cycle,coe_star_mul_self,one_mul,trace_diagonal]
  simp [Complex.re_sum,← Complex.ofReal_pow]

theorem in_basis (h : A.IsHermitian) (r : State R) :
    ∃ p : I → ℝ, (∀ i, 0 ≤ p i) ∧ ∑ i, p i = 1 ∧
      expect A R = ∑ i, h.eigenvalues i * p i := by
  let U : Matrix I I ℂ := h.eigenvectorUnitary
  let G := star U * R * U
  have pos : G.PosSemidef := r.1.conjTranspose_mul_mul_same U
  have tr : G.trace = 1 := by
    have inv : U * star U = 1 := coe_mul_star_self _
    dsimp [G]
    rw [trace_mul_cycle,inv,one_mul,r.2]
  refine ⟨fun i => (G i i).re,fun i => ?_,?_,?_⟩
  · exact (Complex.nonneg_iff.mp (pos.diag_nonneg (i:=i))).1
  · simpa [trace,Complex.re_sum] using congrArg Complex.re tr
  unfold expect
  conv_lhs => rw [h.spectral_theorem,conjStarAlgAut_apply]
  change (U * diagonal (RCLike.ofReal ∘ h.eigenvalues) * star U * R).trace.re = _
  have eq (B : Operator I) : (U * B * star U * R).trace = (B * G).trace := by
    rw [show U * B * star U * R = U * (B * star U * R) by simp [Matrix.mul_assoc],
      trace_mul_comm]
    simp [G,Matrix.mul_assoc]
  rw [eq]
  simp [trace,Complex.re_sum]

theorem signed_le (h : A.IsHermitian) (r : State R) (s b : ℝ)
    (each : ∀ i, s * h.eigenvalues i ≤ b) : s * expect A R ≤ b := by
  obtain ⟨p,nn,total,e⟩ := in_basis h r
  rw [e,mul_sum]
  calc
    _ ≤ ∑ i, b * p i := by
      apply sum_le_sum
      intro i _
      rw [←mul_assoc]
      exact mul_le_mul_of_nonneg_right (each i) (nn i)
    _ = _ := by rw [←mul_sum,total,mul_one]

/-- Choose a bit with no need to find an optimizing advice state. -/
theorem test (h : A.IsHermitian) (small : (A^2).trace.re ≤ 1) (r : State R) :
    sign (offset (A^3).trace.re) * expect A R ≤ beta := by
  rw [moments h 2] at small
  rw [moments h 3]
  exact signed_le h r _ _ (orientation _ small)

end Knowing.AffineAdvice
