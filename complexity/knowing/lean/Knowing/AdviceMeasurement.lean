import Knowing.BinaryReadout

/-! # From an arbitrary isometry and a bit measurement to a sign observable -/

noncomputable section
namespace Knowing.AffineAdvice
open Finset
open Matrix
open scoped Classical ComplexOrder

/-- For a fixed ordinary input, a circuit is an isometry from the advice
space to its working space. The last bit observed partitions the outputs. -/
structure Experiment (I J : Type) [Fintype I] [DecidableEq I] [Fintype J] where
  U : Matrix J I ℂ
  bit : J → Bool
  iso : Uᴴ * U = 1

namespace Experiment

variable {I J : Type} [Fintype I] [DecidableEq I] [Fintype J] [DecidableEq J]
    (E : Experiment I J)

def phase : Operator J := diagonal fun j => (sign (E.bit j) : ℂ)
def pull : Operator I := E.Uᴴ * E.phase * E.U

theorem phase_sym : E.phaseᴴ = E.phase := by
  simp [phase,diagonal_conjTranspose]

theorem phase_sq : E.phase * E.phase = 1 := by
  have e (j) : (sign (E.bit j):ℂ) * (sign (E.bit j):ℂ) = 1 := by
    rw [←sq,←Complex.ofReal_pow,sign_sq,Complex.ofReal_one]
  simp [phase,diagonal_mul_diagonal,e]

theorem pull_sym : E.pullᴴ = E.pull := by
  simp only [pull,conjTranspose_mul,phase_sym,conjTranspose_conjTranspose,Matrix.mul_assoc]

theorem bound : (1 - E.pull^2).PosSemidef := by
  let L := E.phase * E.U - E.U * E.pull
  have eq : Lᴴ * L = 1 - E.pull^2 := by
    have expand : E.Uᴴ * (E.phase * E.U) = E.pull :=
      (Matrix.mul_assoc ..).symm
    have one : E.Uᴴ * (E.phase * (E.phase * E.U)) = 1 := by
      rw [←Matrix.mul_assoc E.phase,phase_sq,Matrix.one_mul,E.iso]
    have two : E.Uᴴ * (E.phase * (E.U * E.pull)) = E.pull * E.pull := by
      rw [←Matrix.mul_assoc E.phase,←Matrix.mul_assoc,expand]
    have three : E.Uᴴ * (E.U * E.pull) = E.pull := by
      rw [←Matrix.mul_assoc,E.iso,Matrix.one_mul]
    dsimp [L]
    rw [conjTranspose_sub,conjTranspose_mul,conjTranspose_mul,phase_sym,pull_sym,
      Matrix.sub_mul,Matrix.mul_sub,Matrix.mul_sub]
    simp only [Matrix.mul_assoc,one,two,three,expand]
    rw [sq]
    abel
  rw [←eq]
  exact posSemidef_conjTranspose_mul_self L

def read : Readout I := ⟨E.pull,E.pull_sym,E.bound⟩

def outState (R : Operator I) : Operator J := E.U * R * E.Uᴴ

omit [DecidableEq J] in
theorem outState_ok {R : Operator I} (r : State R) : State (E.outState R) := by
  refine ⟨r.1.mul_mul_conjTranspose_same _,?_⟩
  rw [outState,trace_mul_cycle,E.iso,one_mul,r.2]

theorem mean (R : Operator I) : expect E.pull R =
    ∑ j, sign (E.bit j) * ((E.outState R) j j).re := by
  have e : trace (E.pull * R) = trace (E.phase * E.outState R) := by
    rw [pull,Matrix.mul_assoc E.Uᴴ,Matrix.mul_assoc E.Uᴴ,trace_mul_comm]
    simp [outState,Matrix.mul_assoc]
  rw [expect,e]
  simp [trace,phase,Complex.re_sum]

def probability (R : Operator I) (y : Bool) :=
  ∑ j, if E.bit j = y then (E.outState R j j).re else (0:ℝ)

theorem observed {R : Operator I} (r : State R) (y : Bool) :
    E.read.success R y = E.probability R y := by
  have one : ∑ j, (E.outState R j j).re = 1 := by
    simpa [trace,Complex.re_sum] using congrArg Complex.re (E.outState_ok r).2
  rw [read,Readout.success]
  dsimp
  rw [mean,←one,mul_sum,←sum_add_distrib,sum_div]
  apply sum_congr rfl
  intro j _
  cases h : E.bit j <;> cases y <;> simp [sign]

end Experiment

end Knowing.AffineAdvice
