import Mathlib.Basic.Real.Basic
import Mathlib.Algebra.Order.BigOperators.Group.Finset
import Mathlib.Algebra.BigOperators.Ring.Finset
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Positivity

/-! The count test for a finite set of possible observations in one pair.
All conditional assumptions on the selected sightlines are explicit.
Neither host symmetry nor the assumed column bound follows from this proof. -/

set_option autoImplicit false
noncomputable section

namespace Gravity.BurstCount
open Finset

def clip (x : ℝ) : ℝ := min 1 (max (-1) x)

theorem opposite (x : ℝ) : clip (-x) = -clip x := by
  unfold clip
  rcases le_total x (-1) with h | h
  · rw [max_eq_left h, max_eq_right (by linarith : -1 ≤ -x),
        min_eq_left (by linarith : 1 ≤ -x), min_eq_right (by linarith : (-1:ℝ) ≤ 1)]
    linarith
  rcases le_total x 1 with k | k
  · rw [max_eq_right h, max_eq_right (by linarith : -1 ≤ -x),
        min_eq_right k, min_eq_right (by linarith : -x ≤ 1)]
  · rw [max_eq_left (by linarith : -x ≤ -1), max_eq_right h,
        min_eq_left k, min_eq_right (by linarith : (-1:ℝ) ≤ 1)]

/-- p is the observed contrast, z the difference between the host
contributions, q the intervening column at the far end. All three are
multiplied by the same positive factor u/c before entering this inequality. -/
theorem price (p z q : ℝ) (hq : 0 ≤ q) (hp : p ≤ z + q) :
    clip p ≤ clip z + q := by
  unfold clip
  rw [← min_add_add_right]
  refine le_min ((min_le_left ..).trans (by linarith)) ?_
  apply (min_le_right ..).trans
  apply max_le
  · exact (le_max_left (-1:ℝ) z).trans (by linarith)
  · have hz : z ≤ max (-1) z := le_max_right ..
    linarith

theorem nonnegative (p : ℝ) : 0 ≤ 1 + clip p := by
  have h : (-1:ℝ) ≤ clip p := le_min (by linarith) (le_max_left ..)
  linarith

/-- Apply at every history for each of the 64 stakes. The weights can
already include the probability of the history and the previous product.
The hypothesis sym holds for exchangeable hosts by opposite. -/
theorem weighted_step {ι : Type*} (s : Finset ι) (w p z q : ι → ℝ) (u : ℝ)
    (hu : 0 ≤ u) (hw : ∀ i ∈ s, 0 ≤ w i)
    (hq : ∀ i ∈ s, 0 ≤ q i)
    (bound : ∀ i ∈ s, p i ≤ z i + q i)
    (sym : ∑ i ∈ s, w i * clip (z i) = 0)
    (cap : ∑ i ∈ s, w i * q i ≤ (∑ i ∈ s, w i) * u) :
    ∑ i ∈ s, w i * (1 + clip (p i)) / (1 + u) ≤ ∑ i ∈ s, w i := by
  have h : ∑ i ∈ s, w i * (1 + clip (p i)) ≤
      ∑ i ∈ s, w i * (1 + (clip (z i) + q i)) := by
    apply sum_le_sum
    intro i hi
    exact mul_le_mul_of_nonneg_left
      (add_le_add_right (price _ _ _ (hq i hi) (bound i hi)) 1) (hw i hi)
  simp only [mul_add, mul_one, sum_add_distrib] at h
  simp only [div_eq_mul_inv, ← sum_mul]
  rw [← div_eq_mul_inv, div_le_iff₀ (by linarith : 0 < 1 + u)]
  simp only [mul_add, mul_one, sum_add_distrib]
  linarith

/-- live n is the expected score in histories still running. hit n is
the cumulative probability of crossing. On first crossing, at least
the cutoff times the new probability leaves live. -/
theorem first_crossing (live hit : ℕ → ℝ)
    (start : live 0 = 1) (zero : hit 0 = 0)
    (pos : ∀ n, 0 ≤ live n)
    (step : ∀ n, live (n+1) + 20 * (hit (n+1) - hit n) ≤ live n)
    (N : ℕ) : hit N ≤ 1/20 := by
  have budget (n : ℕ) : live n + 20 * hit n ≤ 1 := by
    induction n with
    | zero => simp [start, zero]
    | succ i ih => linarith only [ih, step i]
  linarith only [budget N, pos N]

end Gravity.BurstCount
