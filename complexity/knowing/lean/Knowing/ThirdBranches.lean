import Knowing.ThirdDensity

/-! # What one more classical flag permits -/

noncomputable section
namespace Knowing.AffineAdvice.Three
open Finset Batch
open Matrix
open scoped Classical ComplexOrder

def stationary (x : X) (y : Y) := Matrix.diagonal (diagEntry x y)
def moving (x : X) (y : Y) := raw x y - stationary x y

theorem stationary_sym (x : X) (y : Y) : (stationary x y)ᴴ = stationary x y := by
  rw [stationary,diagonal_conjTranspose]
  exact congrArg Matrix.diagonal (funext (diag_star x y))

theorem stationary_sq (x : X) (y : Y) : stationary x y * stationary x y = 1 := by
  rw [stationary,diagonal_mul_diagonal]
  simp [diag_sq]

theorem cross (x : X) (y : Y) :
    raw x y * stationary x y + stationary x y * raw x y = (2:ℂ) • (1 : Operator Wire) := by
  ext i j
  rw [Matrix.add_apply,stationary,mul_diagonal,diagonal_mul,Matrix.smul_apply,
    Matrix.one_apply,smul_eq_mul]
  by_cases h : i = j
  · subst i
    simp [raw,(geometry x j).2.symm,diag_sq]
    norm_num
  by_cases f : i = shift x j
  · subst i
    simp [raw,h,diag_flip]
    ring
  simp [raw,h,f]

theorem moving_sq (x : X) (y : Y) : moving x y * moving x y = (8:ℂ) • (1 : Operator Wire) := by
  have e : moving x y * moving x y = raw x y * raw x y -
      (raw x y * stationary x y + stationary x y * raw x y) +
      stationary x y * stationary x y := by unfold moving; noncomm_ring
  rw [e,raw_sq,cross,stationary_sq,←sub_smul]
  conv_lhs => rhs; rw [← one_smul ℂ (1:Operator Wire)]
  rw [←add_smul]
  norm_num

theorem isolated (l : Row) : l.val < 8 → ∀ u x y,
    eight (fun b => times (amp l u b) (times (main x y b) (bar (amp l u b)))) = (0,0) := by
  fin_cases l <;> decide +kernel

theorem stationary_zero {l : Row} (h : l.val < 8) (u : Wire) (x : X) (y : Y) :
    (stationary x y * outside l u).trace = 0 := by
  have e := congrArg number (isolated l h u x y)
  rw [trace_mul_comm,trace]
  simp [outside,stationary,vecMulVec_apply,vec,diagEntry] at e ⊢
  convert e using 1
  apply sum_congr rfl
  intro b _
  ring

def stronger : ℝ := beta / 2

theorem closer : 1/3 < stronger ∧ stronger < 1 := by
  unfold stronger
  constructor <;> nlinarith only [beta_sq,beta_pos]

def firstEight (x : X) (y : Y) : Readout Wire where
  mat := (stronger:ℂ) • moving x y
  sym := by simp [IsHermitian,moving,hermitian,stationary_sym]
  contract := by
    have eq : (stronger:ℂ) * stronger * 8 = 1 := by
      have a : (beta:ℂ)^2 = 1/2 := by rw [←Complex.ofReal_pow,beta_sq]; norm_num
      unfold stronger
      push_cast
      linear_combination 2*a
    rw [sq,smul_mul_assoc,mul_smul_comm,moving_sq,smul_smul,smul_smul,eq,one_smul,sub_self]
    exact PosSemidef.zero

theorem improved {l : Row} (h : l.val < 8) (u : Wire) (x : X) (y : Y) :
    (firstEight x y).success (state l u) (target l u x y) = (1 + stronger)/2 := by
  have e : ((firstEight x y).mat * state l u).trace =
      ↑(stronger * sign (target l u x y)) := by
    dsimp only [firstEight,state]
    rw [smul_mul_assoc,mul_smul_comm,trace_smul,trace_smul,moving,Matrix.sub_mul,trace_sub,
      unscaled,stationary_zero h,sub_zero,smul_eq_mul,smul_eq_mul,
      inv_mul_cancel_left₀ (positive l).ne',Complex.ofReal_mul]
  rw [Readout.success,expect,e,Complex.ofReal_re]
  rw [mul_left_comm,←sq,sign_sq,mul_one]

def ninth (x : X) (y : Y) : Readout Wire where
  mat := stationary x y
  sym := stationary_sym _ _
  contract := by rw [sq,stationary_sq,sub_self]; exact PosSemidef.zero

theorem last_check : ∀ u x y,
    eight (fun b => times (amp 8 u b) (times (main x y b) (bar (amp 8 u b)))) =
      (pm (target 8 u x y),0) := by decide +kernel

theorem certain (u : Wire) (x : X) (y : Y) :
    (ninth x y).success (state 8 u) (target 8 u x y) = 1 := by
  have tr : (stationary x y * outside 8 u).trace = ↑(sign (target 8 u x y)) := by
    have e := congrArg number (last_check u x y)
    rw [trace_mul_comm,trace]
    simp [outside,stationary,vecMulVec_apply,vec,diagEntry] at e ⊢
    convert e using 1
    apply sum_congr rfl
    intro b _
    ring
  have eq : state 8 u = outside 8 u := by
    have e : weight 8 = 1 := by decide
    rw [state,e]
    simp
  simp only [Readout.success,expect,ninth,eq,tr,Complex.ofReal_re,←sq,sign_sq]
  norm_num

/-- A separately readable flag stores the test l = 8. It is fixed before
the input and takes one additional bit. -/
def flagged (isNinth : Bool) (x : X) (y : Y) :=
  if isNinth then ninth x y else firstEight x y

theorem extra (l : Row) (u : Wire) (x : X) (y : Y) :
    2/3 < (1 + stronger)/2 ∧ (1 + stronger)/2 ≤
      (flagged (decide (l = 8)) x y).success (state l u) (target l u x y) := by
  refine ⟨by linarith only [closer.1],?_⟩
  by_cases h : l = 8
  · subst l
    simp only [decide_true,flagged,↓reduceIte,certain]
    linarith only [closer.2]
  have small := (show ∀ k : Row, k ≠ 8 → k.val < 8 by decide) l h
  simp only [decide_eq_false h,flagged,Bool.false_eq_true,↓reduceIte,improved small,le_refl]

end Knowing.AffineAdvice.Three
