import Knowing.AdviceObservables

/-! # Counting the words admitting any pure advice state with a given bias -/

noncomputable section
namespace Knowing.MarkedOracle
open Finset
open scoped Classical

namespace Advice
open Matrix

variable {W I X : Type} [Fintype W] [Fintype I] [Fintype X]

theorem asResponse (a : Frame W I) (P : Matrix W I ℝ) (eq : ∀ w i, a.state w i = P w i)
    (A : Matrix I I ℝ) (w : W) : a.response A w = readout P A w := by
  simp only [Frame.response,eq,readout,Matrix.mul_apply,transpose_apply,sum_mul]
  exact sum_comm

/-- Distinct states are not required. In a fixed orthonormal basis the
readout for query x is a symmetric contraction A x. The theorem makes no
diagonal-coordinate assumption about the collection of advice states. -/
theorem count [Nonempty X] {f : W → X → ℝ} {ρ e : ℝ} (d : Spread f ρ)
    (P : Matrix W I ℝ) (unit : ∀ w, ∑ i, (P w i)^2 = 1)
    (A : X → Matrix I I ℝ) (sym : ∀ x, (A x)ᵀ = A x)
    (ok : ∀ x, shrink (A x)) (pos : 0 ≤ e)
    (wins : ∀ w, e * Fintype.card X ≤ ∑ x, f w x * readout P (A x) w) :
    (e^2 - ρ) * Fintype.card W ≤ (Fintype.card I : ℝ) := by
  obtain ⟨U,left,right,orth⟩ := axes P
  have norm (w) : ∑ i, ((P*U) w i)^2 = 1 := (moved_norm P right w).trans (unit w)
  obtain ⟨a,eq⟩ := normalize (P*U) norm orth
  apply list d a (A:=fun x => Uᵀ * A x * U) (fun x => costs left right (sym x) (ok x)) pos
  intro w
  simp only [asResponse a (P*U) eq, moved P _ right]
  exact wins w

end Advice

end Knowing.MarkedOracle
