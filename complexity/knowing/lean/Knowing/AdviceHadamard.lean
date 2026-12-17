import Knowing.AdviceMeasurement
import Knowing.ExactAffineCode

/-! # An isometry and one-bit measurement attaining the threshold -/

noncomputable section
namespace Knowing.AffineAdvice
open Finset
open Matrix
open scoped Classical ComplexOrder

open Batch
open scoped Kronecker

/-- Apply Hadamard exactly when the distinguished input coordinate is one. -/
def basis (b : Bool) : Operator Qubit :=
  if b then !![↑beta,↑beta;↑beta,-↑beta] else 1

theorem basis_iso (b : Bool) : (basis b)ᴴ * basis b = 1 := by
  have e : (beta:ℂ)^2 = 1/2 := by rw [←Complex.ofReal_pow,beta_sq]; norm_num
  cases b
  · simp [basis]
  ext i j
  fin_cases i <;> fin_cases j <;>
    simp [basis,Matrix.mul_apply,Fin.sum_univ_two] <;> ring_nf <;> rw [e] <;> norm_num

def wordBit (i : Qubit) := decide (i = 1)

theorem basis_read (b : Bool) :
    (basis b)ᴴ * diagonal (fun i => (sign (wordBit i) : ℂ)) * basis b = pauli b := by
  have e : (beta:ℂ)^2 = 1/2 := by rw [←Complex.ofReal_pow,beta_sq]; norm_num
  ext i j
  cases b <;> fin_cases i <;> fin_cases j <;>
    simp [basis,Matrix.mul_apply,Fin.sum_univ_two,wordBit,pauli,sign] <;> ring_nf <;>
    rw [e] <;> norm_num

variable {r : ℕ}

def circuit (x : Masks (r+1)) : Experiment (Register r) (Register r) where
  U := basis (x 0) ⊗ₖ 1
  bit p := wordBit p.1 ^^ parity p.2 (tail x)
  iso := by
    rw [conjTranspose_kronecker,←mul_kronecker_mul,basis_iso,conjTranspose_one,
      Matrix.one_mul,one_kronecker_one]

theorem circuit_observable (x : Masks (r+1)) : (circuit x).pull = (decode x).mat := by
  have phase : (circuit x).phase =
      diagonal (fun i => (sign (wordBit i) : ℂ)) ⊗ₖ control (tail x) := by
    simp [Experiment.phase,circuit,control,diagonal_kronecker_diagonal,sign_xor]
  rw [Experiment.pull,phase]
  dsimp only [circuit,decode]
  rw [conjTranspose_kronecker,←mul_kronecker_mul,←mul_kronecker_mul,basis_read,
    conjTranspose_one,Matrix.one_mul,Matrix.mul_one]

theorem circuit_answer (a x : Masks (r+1)) (s : Bool) :
    (circuit x).probability (advice a s) (affine a s x) = 1 - error := by
  rw [←Experiment.observed _ (valid _ _),←exact_answer a s x]
  simp only [Readout.success,Experiment.read,circuit_observable]

end Knowing.AffineAdvice
