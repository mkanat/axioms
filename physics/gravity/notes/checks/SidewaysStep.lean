import Mathlib.Analysis.Calculus.Deriv.Add
import Mathlib.Analysis.Calculus.Deriv.Inv
import Mathlib.Analysis.Calculus.Deriv.Pow
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring

/-! Conditional predictions for the proposed compact pair in shape_rule.md.
All lengths use the gap between successive marks as the unit. -/

set_option autoImplicit false
noncomputable section
namespace SidewaysStep

def work (M L r : ℝ) := M / r * (1 + L^2 / r^2)

def inward (M r s : ℝ) := M / r^2 * (1 + 3*s^2)

theorem slope (M L : ℝ) {r : ℝ} (hr : 0 < r) :
    HasDerivAt (work M L) (-inward M r (L/r)) r := by
  have h := ((hasDerivAt_const r M).div (hasDerivAt_id' r) hr.ne').mul
    ((hasDerivAt_const r (1:ℝ)).add
      ((hasDerivAt_const r (L^2)).div ((hasDerivAt_id' r).pow 2) (pow_ne_zero 2 hr.ne')))
  convert h using 1
  · rfl
  · simp only [inward, Pi.add_apply, Pi.div_apply, Pi.pow_apply]
    field_simp
    ring

/-- For a previous step perpendicular to x, only the term in v contributes
to the change along the step. Use eta for the count factor. -/
def along (M eta r s : ℝ) :=
  -(2/5) * eta * M * (M/r^3) * r^2 * (24*(s^2/r^2) - 8*(M/r^3)) * s

theorem factor (M eta s : ℝ) {r : ℝ} (hr : 0 < r) :
    along M eta r s =
    16/5 * eta * M^2/r^3 * s * (inward M r 0 * r - 3*s^2) := by
  unfold along inward
  field_simp
  ring

theorem three_releases {M eta r s : ℝ} (hm : 0 < M) (he : 0 < eta)
    (hr : 0 < r) (hs : 0 < s) (setup : 6*s^2 = inward M r 0 * r) :
    0 < along M eta r s ∧
    along M eta r (2*s) = -4 * along M eta r s ∧
    inward M r (2*s) - inward M r 0 =
      4 * (inward M r s - inward M r 0) := by
  rw [factor M eta s hr, factor M eta (2*s) hr, ← setup]
  constructor
  · rw [show 6*s^2 - 3*s^2 = 3*s^2 by ring]
    positivity
  constructor
  · ring
  · unfold inward
    ring

end SidewaysStep
