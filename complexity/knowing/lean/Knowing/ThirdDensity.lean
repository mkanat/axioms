import Knowing.ThirdObservable

/-! # Normalized three-qubit advice attains the one-third error -/

noncomputable section
namespace Knowing.AffineAdvice.Three
open Finset Batch
open Matrix
open scoped Classical ComplexOrder

def outside (l : Row) (u : Wire) := vecMulVec (vec l u) (star (vec l u))
def state (l : Row) (u : Wire) := (weight l:ℂ)⁻¹ • outside l u

theorem positive (l : Row) : 0 < (weight l:ℂ) := by
  unfold weight
  split <;> norm_num

theorem density (l : Row) (u : Wire) : State (state l u) := by
  have h : (outside l u).trace = (weight l:ℂ) := by
    rw [outside,trace_vecMulVec]
    exact mass l u
  refine ⟨(posSemidef_vecMulVec_self_star (vec l u)).smul (inv_nonneg.mpr (positive l).le),?_⟩
  rw [state,trace_smul,h,smul_eq_mul,inv_mul_cancel₀ (positive l).ne']

theorem unscaled (l : Row) (u : Wire) (x : X) (y : Y) :
    (raw x y * outside l u).trace = (weight l:ℂ) * ↑(sign (target l u x y)) := by
  rw [trace_mul_comm,←scored,trace]
  apply sum_congr rfl
  intro b _
  rw [diag_apply,column]
  simp [outside,vecMulVec_apply]
  ring

theorem value (l : Row) (u : Wire) (x : X) (y : Y) :
    (observable x y * state l u).trace = ↑(sign (target l u x y) / 3) := by
  rw [observable,state,smul_mul_assoc,mul_smul_comm,trace_smul,trace_smul,
    unscaled,smul_eq_mul,smul_eq_mul,inv_mul_cancel_left₀ (positive l).ne']
  push_cast
  ring

theorem two_thirds (l : Row) (u : Wire) (x : X) (y : Y) :
    (measurement x y).success (state l u) (target l u x y) = 2/3 := by
  simp only [Readout.success,measurement,expect,value,Complex.ofReal_re]
  nlinarith only [sign_sq (target l u x y)]

end Knowing.AffineAdvice.Three
