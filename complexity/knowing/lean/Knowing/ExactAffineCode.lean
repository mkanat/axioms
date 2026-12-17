import Knowing.AdviceRegister

/-! # The exact pointwise and average thresholds for signed parity -/

noncomputable section
namespace Knowing.AffineAdvice
open Finset
open Matrix
open scoped Classical ComplexOrder

open Batch
open scoped Kronecker

variable {r : ℕ}

theorem split (a : Masks (r+1)) (s : Bool) (x : Masks (r+1)) :
    affine a s x = ((if x 0 then s ^^ a 0 else s) ^^ parity (tail a) (tail x)) := by
  unfold affine parity dotProduct
  rw [Fin.sum_univ_succ]
  change (s ^^ (x 0 * a 0 + parity (tail a) (tail x))) =
    ((if x 0 then s ^^ a 0 else s) ^^ parity (tail a) (tail x))
  cases x 0 <;> cases a 0 <;> cases s <;>
    cases parity (tail a) (tail x) <;> decide

theorem bias (a : Masks (r+1)) (s : Bool) (x : Masks (r+1)) :
    expect (decode x).mat (advice a s) = sign (affine a s x) * beta := by
  unfold expect advice
  dsimp only [decode]
  rw [←mul_kronecker_mul,trace_kronecker,answer,read_classical,split,sign_xor,
    ←Complex.ofReal_mul,Complex.ofReal_re]
  ring

theorem exact_answer (a : Masks (r+1)) (s : Bool) (x : Masks (r+1)) :
    (decode x).success (advice a s) (affine a s x) = 1 - error := by
  rw [Readout.success,bias,←mul_assoc,←sq,sign_sq,error]
  ring

/-- The same optimal observable works for every label and the same advice
works on every input. The converse allows mixed states and bounds even the
mean success on the uniform distribution. -/
theorem minimax (r : ℕ) :
    (∀ a : Masks (r+1), ∀ s, State (advice a s) ∧
      ∀ x, (decode x).success (advice a s) (affine a s x) = 1 - error) ∧
    (∀ B : Masks (r+1) → Readout (Register r), ∃ a s, ∀ R, State R →
      accuracy B R a s ≤ 1 - error) :=
  ⟨fun a s => ⟨valid a s,exact_answer a s⟩,fun B => hard B (capacity r).le⟩

end Knowing.AffineAdvice
