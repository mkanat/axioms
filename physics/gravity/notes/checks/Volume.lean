import Mathlib.Analysis.SpecificLimits.Basic
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.LinearCombination
import Mathlib.Tactic.Ring

/-! Consecutive readings of the square root of a volume. The choice of a
background law, the use of volume ratios alone, and continuity in the limit
of negligible matter are hypotheses. -/

set_option autoImplicit false

namespace Gravity.Volume

open Filter Topology

/-- Four positive readings. A constant difference of products is
equivalent to a constant coefficient in a three-reading recurrence. -/
theorem invariant (a b c d : ℝ) (hb : b ≠ 0) (hc : c ≠ 0) :
    b^2 - a*c = c^2 - b*d ↔ (a+c)/b = (b+d)/c := by
  rw [div_eq_div_iff hb hc]
  constructor <;> intro h <;> linarith only [h]

/-- One step of an expanding solution with two possible geometric factors
L and 1/L. The first ratio r is b/a, the next ratio s is c/b. -/
theorem two_ratios (a b c L : ℝ) (hb : b ≠ 0)
    (recurrence : a + c = (L + 1/L) * b) :
    c/b = L + 1/L - 1/(b/a) := by
  rw [show c = (L + 1/L)*b - a by linarith only [recurrence]]
  rw [sub_div, mul_div_cancel_right₀ _ hb, one_div_div]

/-- Distance from the growing geometric ratio contracts at each step. -/
theorem contraction (L r s : ℝ) (hL : 1 < L) (hr : L ≤ r)
    (step : s = L + 1/L - 1/r) :
    0 ≤ s-L ∧ s-L ≤ (1/L^2)*(r-L) := by
  have h : 0 < L := by linarith
  have t : 0 < r := lt_of_lt_of_le h hr
  rw [step]
  constructor
  · field_simp
    linarith
  · field_simp
    nlinarith [sq_nonneg (r-L)]

/-- A strength calculated from ratios with a fixed recurrence coefficient
can only take the value it takes on the pure growing solution. The
continuity premise is only needed at that one ratio. -/
theorem unique (L : ℝ) (r : ℕ → ℝ) (f : ℝ → ℝ)
    (hL : 1 < L) (hr : L ≤ r 0)
    (step : ∀ n, r (n+1) = L + 1/L - 1/(r n))
    (fixed : ∀ n, f (r (n+1)) = f (r n))
    (regular : ContinuousAt f L) :
    f (r 0) = f L := by
  have hp : 0 ≤ 1/L^2 := one_div_nonneg.mpr (sq_nonneg _)
  have small : 1/L^2 < 1 := (div_lt_one (by nlinarith : 0 < L^2)).mpr (by nlinarith)
  have est (n : ℕ) :
      0 ≤ r n - L ∧ r n - L ≤ (1/L^2)^n * (r 0-L) ∧ f (r n) = f (r 0) := by
    induction n with
    | zero => simp [sub_nonneg.mpr hr]
    | succ n ih =>
      have b := contraction L _ _ hL (sub_nonneg.mp ih.1) (step n)
      refine ⟨b.1, b.2.trans ?_, (fixed n).trans ih.2.2⟩
      rw [pow_succ' (1/L^2) n, mul_assoc]
      exact mul_le_mul_of_nonneg_left ih.2.1 hp
  have bound := (tendsto_pow_atTop_nhds_zero_of_lt_one hp small).mul_const (r 0-L)
  rw [zero_mul] at bound
  have t : Tendsto r atTop (𝓝 L) := by
    have t' := squeeze_zero (fun n => (est n).1) (fun n => (est n).2.1) bound
    simpa using t'.add_const L
  have lim := regular.tendsto.comp t
  rw [show f ∘ r = fun _ => f (r 0) from funext fun n => (est n).2.2] at lim
  exact tendsto_nhds_unique tendsto_const_nhds lim

end Gravity.Volume
