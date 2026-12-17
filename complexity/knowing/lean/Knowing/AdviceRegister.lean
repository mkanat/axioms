import Knowing.AdviceQubit
import Knowing.AffineBound
import Mathlib.Analysis.Matrix.Order

/-! # The exact advice register for affine functions on m bits -/

noncomputable section
namespace Knowing.AffineAdvice
open Finset
open Matrix
open scoped Classical ComplexOrder

open Batch
open scoped Kronecker

variable {r : ℕ}

abbrev Register (r : ℕ) := Qubit × Masks r

theorem capacity (r) : Fintype.card (Register r) = Fintype.card (Masks (r+1)) := by
  simp [Register,Masks,Qubit,pow_succ,mul_comm]

def tail (a : Masks (r+1)) : Masks r := fun i => a i.succ

def classical (a : Masks r) : Operator (Masks r) :=
  diagonal (fun b => if b = a then 1 else 0)

theorem fixed (a : Masks r) : State (classical a) := by
  constructor
  · apply PosSemidef.diagonal
    intro i
    change (0:ℂ) ≤ if i = a then 1 else 0
    split <;> simp
  simp [classical]

def advice (a : Masks (r+1)) (s : Bool) : Operator (Register r) :=
  encode s (s ^^ a 0) ⊗ₖ classical (tail a)

theorem valid (a : Masks (r+1)) (s : Bool) : State (advice a s) := by
  have k := density s (s ^^ a 0)
  have h := fixed (tail a)
  exact ⟨k.1.kronecker h.1, by rw [advice,trace_kronecker,k.2,h.2,mul_one]⟩

def control (x : Masks r) : Operator (Masks r) :=
  diagonal (fun b => (sign (parity b x) : ℂ))

theorem control_sym (x : Masks r) : (control x).IsHermitian := by
  rw [IsHermitian,control,diagonal_conjTranspose]
  simp

theorem control_sq (x : Masks r) : control x * control x = 1 := by
  rw [control,diagonal_mul_diagonal]
  have e (b : Masks r) : (sign (parity b x):ℂ) * (sign (parity b x):ℂ) = 1 := by
    rw [←sq,←Complex.ofReal_pow,sign_sq,Complex.ofReal_one]
  simp [e]

theorem read_classical (a x : Masks r) :
    trace (control x * classical a) = ↑(sign (parity a x)) := by
  simp [control,classical,diagonal_mul_diagonal,mul_ite]

def decode (x : Masks (r+1)) : Readout (Register r) where
  mat := pauli (x 0) ⊗ₖ control (tail x)
  sym := by
    rw [IsHermitian,conjTranspose_kronecker,(pauli_sym _).eq,(control_sym _).eq]
  contract := by
    rw [sq,←mul_kronecker_mul,pauli_sq,control_sq,one_kronecker_one,sub_self]
    exact PosSemidef.zero

end Knowing.AffineAdvice
