import Knowing.Weight
import Mathlib.Analysis.SpecialFunctions.Log.Basic
import Mathlib.Analysis.SpecificLimits.Normed

/-! # What a shared binary label contributes to price -/

noncomputable section
namespace Knowing.Routing
open Finset
open scoped Classical

open Real Filter

/-- No positive exponential growth is bounded by the number of binary types. -/
private theorem remove_types {a b : ℝ} (hb : 0 < b)
    (h : ∀ n : ℕ, a^n ≤ (n+1 : ℝ)*b^n) : a ≤ b := by
  by_contra! hg
  have g : 1 < a/b := (one_lt_div hb).mpr hg
  obtain ⟨n,hn,h₁⟩ := ((tendsto_pow_const_div_const_pow_of_one_lt 1 g).eventually
    (gt_mem_nhds (show (0:ℝ) < 1/2 by norm_num)) |>.and (eventually_ge_atTop 1)).exists
  have pos : 0 < (a/b)^n := pow_pos (lt_trans zero_lt_one g) _
  rw [pow_one,div_lt_iff₀ pos] at hn
  have hn' : (1:ℝ) ≤ n := by exact_mod_cast h₁
  have h₂ : (a/b)^n ≤ (n:ℝ) + 1 := by
    rw [div_pow,div_le_iff₀ (pow_pos hb _)]
    exact h n
  linarith

/-- A word has n bits, j of them zero. The left side prices the full
direct sum, in natural logarithms. The right side first takes n copies
and then copies the type label to the rest of the sites. -/
def CopyBound (scale d parent left right : ℝ) : Prop :=
  ∀ n j : ℕ, j ≤ n →
    scale * log (n.choose j) + (j:ℝ)*left + ((n-j : ℕ):ℝ)*right ≤
      (n:ℝ)*parent + (scale-d)*log (n.choose j)

variable {scale d x a b D : ℝ}

/-- The scale for the full set of sites cancels. Only the distance
between the two endpoints of the shared bit matters. -/
theorem term (c : CopyBound scale d x a b) (hp : 0 < D) (hd : D ≤ d)
    (n j : ℕ) (hj : j ≤ n) :
    exp (a/D)^j * exp (b/D)^(n-j) * (n.choose j : ℝ) ≤ exp (x/D)^n := by
  have ch : (1:ℝ) ≤ n.choose j := by exact_mod_cast Nat.choose_pos hj
  have copies := c n j hj
  have diff := mul_le_mul_of_nonneg_right hd (log_nonneg ch)
  rw [← Split.exp_times, ← Split.exp_times, ← Split.exp_times]
  calc
    _ = exp ((j:ℝ)*(a/D) + ((n-j : ℕ):ℝ)*(b/D) + log (n.choose j)) := by
      rw [exp_add,exp_add,exp_log (by linarith)]
    _ ≤ exp ((n:ℝ)*(x/D)) := by
      apply exp_le_exp.mpr
      field_simp
      linarith

theorem branch (c : CopyBound scale d x a b) (hp : 0 < D) (hd : D ≤ d) :
    exp (a/D) + exp (b/D) ≤ exp (x/D) := by
  apply remove_types (exp_pos _)
  intro n
  rw [add_pow]
  calc
    _ ≤ ∑ _j ∈ range (n+1), exp (x/D)^n :=
      sum_le_sum fun j hj => term c hp hd _ _ (Nat.le_of_lt_succ (mem_range.mp hj))
    _ = _ := by simp [nsmul_eq_mul]

end Knowing.Routing
