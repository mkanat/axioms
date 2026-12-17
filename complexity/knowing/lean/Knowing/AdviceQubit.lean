import Knowing.BinaryReadout
import Mathlib.Tactic.FinCases

/-! # One qubit holding either of two requested signs -/

noncomputable section
namespace Knowing.AffineAdvice
open Finset
open Matrix
open scoped Classical ComplexOrder

abbrev Qubit := Fin 2

/-- The two Bloch coordinates are prescribed independently by the signs. -/
def encode (b c : Bool) : Operator Qubit :=
  !![((1 + sign b * beta)/2 : ℝ), ((sign c * beta)/2 : ℝ);
     ((sign c * beta)/2 : ℝ), ((1 - sign b * beta)/2 : ℝ)]

def pauli (ask : Bool) : Operator Qubit :=
  if ask then !![0,1;1,0] else !![1,0;0,-1]

theorem pauli_sym (ask : Bool) : (pauli ask).IsHermitian := by
  apply Matrix.ext
  intro i j
  cases ask <;> fin_cases i <;> fin_cases j <;> simp [pauli]

theorem pauli_sq (ask : Bool) : pauli ask * pauli ask = 1 := by
  ext i j
  cases ask <;> fin_cases i <;> fin_cases j <;>
    simp [pauli,Matrix.mul_apply,Fin.sum_univ_two]

theorem encode_sym (b c : Bool) : (encode b c).IsHermitian := by
  apply Matrix.ext
  intro i j
  fin_cases i <;> fin_cases j <;> simp [encode]

theorem pure (b c : Bool) : encode b c * encode b c = encode b c := by
  have p (x) : ((sign x:ℂ) * (beta:ℂ))^2 = 1/2 := by
    rw [mul_pow,←Complex.ofReal_pow,sign_sq,←Complex.ofReal_pow,beta_sq]
    norm_num
  ext i j
  fin_cases i <;> fin_cases j <;>
    simp [Matrix.mul_apply,Fin.sum_univ_two,encode] <;>
    ring_nf <;> linear_combination p b / 4 + p c / 4

theorem density (b c : Bool) : State (encode b c) := by
  constructor
  · have h := posSemidef_conjTranspose_mul_self (encode b c)
    rwa [(encode_sym b c).eq,pure] at h
  rw [trace_fin_two]
  simp [encode]
  ring

theorem answer (b c ask : Bool) :
    trace (pauli ask * encode b c) = ↑(sign (if ask then c else b) * beta) := by
  cases ask <;> simp [trace_fin_two,pauli,encode]
  ring

end Knowing.AffineAdvice
