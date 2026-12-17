import Mathlib.Analysis.SpecialFunctions.Log.Deriv
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

/-! # A rational prediction rule with a quadratic lower bound on log gain -/

noncomputable section
namespace Knowing.SpectralCode
open Finset
open scoped Classical

open Real

def weight (x : ℝ) : ℝ := 1 + 3*x/(x^2+3)

private theorem num_pos (x : ℝ) : 0 < x^2+3*x+3 := by
  nlinarith [sq_nonneg (2*x+3)]

theorem weight_pos (x : ℝ) : 0 < weight x := by
  unfold weight
  have p : 0 < x^2+3 := by positivity
  field_simp
  linarith [num_pos x]

theorem normalized (x : ℝ) : weight x / 2 + weight (-x) / 2 = 1 := by
  unfold weight
  rw [neg_sq]
  ring

def excess (x : ℝ) : ℝ := log (weight x) - x + x^2/2

private theorem slope (x : ℝ) :
    HasDerivAt excess (x^3*(x^2+2*x+3) / ((x^2+3)*(x^2+3*x+3))) x := by
  have den : 0 < x^2+3 := by positivity
  have num := num_pos x
  have id : HasDerivAt (fun t : ℝ => t) 1 x := hasDerivAt_id' x
  have w := (((id.const_mul 3).div ((id.pow 2).add_const 3) den.ne').const_add 1)
  have h := ((w.log (weight_pos x).ne').sub id).add ((id.pow 2).div_const 2)
  convert h using 1
  · rfl
  dsimp
  rw [show (1:ℝ) + 3*x/(x^2+3) = (x^2+3*x+3)/(x^2+3) by field_simp; ring]
  generalize ht : x^2+3*x+3 = t at *
  field_simp
  subst t
  ring

theorem gain (x : ℝ) : x - x^2/2 ≤ log (weight x) := by
  have zero : excess 0 = 0 := by norm_num [excess,weight]
  have smooth : Differentiable ℝ excess := fun t => (slope t).differentiableAt
  have up : excess 0 ≤ excess x := by
    rcases le_total 0 x with hp|hn
    · refine monotoneOn_of_deriv_nonneg (convex_Ici (0:ℝ))
        smooth.continuous.continuousOn smooth.differentiableOn ?_ Set.self_mem_Ici hp hp
      intro y hy
      have yp : 0 ≤ y := interior_subset hy
      rw [(slope y).deriv]
      positivity
    · refine antitoneOn_of_deriv_nonpos (convex_Iic (0:ℝ))
        smooth.continuous.continuousOn smooth.differentiableOn ?_ hn Set.self_mem_Iic hn
      intro y hy
      have yn : y ≤ 0 := interior_subset hy
      rw [(slope y).deriv]
      have p := num_pos y
      refine div_nonpos_of_nonpos_of_nonneg (mul_nonpos_of_nonpos_of_nonneg ?_ ?_) (by positivity)
      · rw [show 3 = 2+1 from rfl,pow_succ]
        exact mul_nonpos_of_nonneg_of_nonpos (sq_nonneg _) yn
      · nlinarith [sq_nonneg (y+1)]
  rw [zero,excess] at up
  linarith

end Knowing.SpectralCode
