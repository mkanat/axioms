import Mathlib.Analysis.Matrix.PosDef
import Mathlib.Tactic.Linarith

/-! # The critical bias and a test using the second and third moments -/

noncomputable section
namespace Knowing.AffineAdvice
open Finset
open Matrix
open scoped Classical ComplexOrder

def beta := Real.sqrt (1/2)
def error := (1-beta) / 2
def sign (s : Bool) : ℝ := if s then -1 else 1

theorem beta_pos : 0 < beta := Real.sqrt_pos.mpr (by norm_num)
theorem beta_sq : beta^2 = 1/2 := Real.sq_sqrt (by norm_num)
theorem beta_lt : beta < 1 := by nlinarith only [beta_sq]
theorem error_pos : 0 < error := by unfold error; linarith only [beta_lt]

theorem sign_xor (a b : Bool) : sign (a ^^ b) = sign a * sign b := by
  cases a <;> cases b <;> norm_num [sign]

theorem sign_sq (a : Bool) : sign a ^ 2 = 1 := by cases a <;> norm_num [sign]

variable {I : Type} [Fintype I]

/-- If one eigenvalue beats the critical bias, its cube dominates the
entire rest of the third moment. Equality at the endpoint is allowed. -/
theorem cube_positive (a : I → ℝ) (bound : ∑ i, a i ^ 2 ≤ 1)
    (i : I) (large : beta < a i) : 0 < ∑ j, a j ^ 3 := by
  let S := univ.erase i
  have h : ∑ j ∈ S, a j ^ 2 + a i ^ 2 ≤ 1 := by
    rwa [show S = univ.erase i from rfl,sum_erase_add _ _ (mem_univ i)]
  have sq : 1/2 < a i ^ 2 := by nlinarith only [large,beta_sq,beta_pos]
  have pos : 0 < a i := beta_pos.trans large
  have small : -(a i) * ∑ j ∈ S, a j ^ 2 ≤ ∑ j ∈ S, a j ^ 3 := by
    rw [mul_sum]
    apply sum_le_sum
    intro j hj
    have le : a j ^ 2 ≤ ∑ k ∈ S, a k ^ 2 :=
      single_le_sum (f:=fun k => a k ^ 2) (fun _ _ => sq_nonneg _) hj
    have gt : -(a i) ≤ a j := by nlinarith only [le,h,sq,pos]
    linarith only [mul_le_mul_of_nonneg_right gt (sq_nonneg (a j))]
  have tight : ∑ j ∈ S, a j ^ 2 < a i ^ 2 := by linarith only [h,sq]
  have t := mul_lt_mul_of_pos_left tight pos
  have split : ∑ j ∈ S, a j ^ 3 + a i ^ 3 = ∑ j, a j ^ 3 :=
    sum_erase_add _ _ (mem_univ i)
  linarith only [small,t,split]

def offset (t : ℝ) : Bool := decide (0 < t)

theorem orientation (a : I → ℝ) (bound : ∑ i, a i ^ 2 ≤ 1) (i : I) :
    sign (offset (∑ j, a j ^ 3)) * a i ≤ beta := by
  by_cases h : 0 < ∑ j, a j ^ 3
  · simp only [sign,offset,decide_eq_true h,↓reduceIte,neg_one_mul]
    by_contra! gt
    have bad := cube_positive (fun j => -a j) (by simpa using bound) i gt
    simp only [show ∀ x : ℝ, (-x)^3 = -(x^3) from fun x => by ring,sum_neg_distrib] at bad
    linarith only [bad,h]
  simp only [sign,offset,decide_eq_false h,Bool.false_eq_true,↓reduceIte,one_mul]
  exact le_of_not_gt fun lt => h (cube_positive a bound i lt)

end Knowing.AffineAdvice
