import Mathlib.Basic.Real.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

/-! Algebra in the neutron level comparison. The ODE, integrals,
spectral brackets and differentiation are inputs to these lemmas. -/

set_option autoImplicit false
namespace OrderedLevels

/-- Away from the nodes a stationary sliding integral has negative
second derivative. Both endpoints have the same positive h. -/
theorem stationary (h m₁ m₂ : ℝ) (hh : 0 < h) (hm : m₂ < m₁) :
    2*m₂*h - h^2 - (2*m₁*h - h^2) < 0 := by
  have : 0 < (m₁ - m₂)*h := mul_pos (sub_pos.mpr hm) hh
  linarith

/-- Compare distances measured from the two zeros. I is the integral
of the product divided by the final product. The Wronskian gives the
difference of logarithmic derivatives. -/
theorem compareFromZero (a b m₁ m₂ I u : ℝ)
    (order : a < b) (wr : m₁ - m₂ = (b-a)*I)
    (decrease : (m₁+m₂)*I < 1) :
    a + u + m₁^2 < b + u + m₂^2 := by
  have h : 0 < (b-a)*(1-(m₁+m₂)*I) :=
    mul_pos (sub_pos.mpr order) (sub_pos.mpr decrease)
  have e : b + u + m₂^2 - (a + u + m₁^2) = (b-a)*(1-(m₁+m₂)*I) := by
    calc
      _ = b - a - (m₁+m₂)*(m₁-m₂) := by ring
      _ = _ := by rw [wr]; ring
  exact sub_pos.mp (e.symm ▸ h)

/-- The two parts of a window containing a zero cover the comparison
window once when placed against its right and left ends. -/
theorem placeWindow (L R a b c : ℝ) (hl : c-b ≤ L) (hr : b-a ≤ R) :
    c-a ≤ L+R := by linarith

/-- Variance bound from a squared residual and the next level.
D is a positive lower bound on the distance to the next level. -/
theorem lowerLevel (r actual nextLevel variance bound D cost : ℝ)
    (hd : 0 < D) (gap : D ≤ nextLevel-r)
    (spec : 0 ≤ variance+(r-nextLevel)*(r-actual))
    (hv : variance ≤ bound) (pay : bound ≤ D*cost)
    (hc : 0 ≤ cost) : r-cost ≤ actual := by
  have h := mul_le_mul_of_nonneg_right gap hc
  by_contra! bad
  have k := mul_pos (show 0 < nextLevel-r by linarith) (sub_pos.mpr bad)
  linarith

/-- Reflection of the real axis exchanges the two variance bounds. -/
theorem upperLevel (r actual prevLevel variance bound D cost : ℝ)
    (hd : 0 < D) (gap : D ≤ r-prevLevel)
    (spec : 0 ≤ variance+(r-prevLevel)*(r-actual))
    (hv : variance ≤ bound) (pay : bound ≤ D*cost)
    (hc : 0 ≤ cost) : actual ≤ r+cost := by
  have hh := lowerLevel (-r) (-actual) (-prevLevel) variance bound D cost hd
    (by linarith) (by linarith) hv pay hc
  linarith

end OrderedLevels
