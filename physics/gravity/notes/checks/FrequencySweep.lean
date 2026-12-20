import Mathlib.Analysis.Calculus.Deriv.Add
import Mathlib.Analysis.Calculus.Deriv.Inv
import Mathlib.Analysis.Calculus.Deriv.Mul
import Mathlib.Algebra.Order.BigOperators.Group.Finset
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

/-! Algebra for a slowly shrinking circular orbit in sideways_loss.md.
The balance law and the tangent inequalities are hypotheses. -/

set_option autoImplicit false
noncomputable section
namespace FrequencySweep

/-- J = (L/M)^2 = Z/y. -/
theorem areaRateSlope {Z : ℝ → ℝ} {y d : ℝ} (hy : 0 < y)
    (hZ : HasDerivAt Z d y) :
    HasDerivAt (fun x => Z x / x) (-(Z y - y*d) / y^2) y := by
  convert hZ.div (hasDerivAt_id' y) hy.ne' using 1
  ring

/-- k is the positive leading fractional loss coefficient for J.
The balance equation uses dJ/dy = (dJ/dt) (dt/dy). -/
theorem duration {z y k b d t : ℝ} (hz : 0 < z) (hy : 0 < y)
    (hk : 0 < k) (hb : 0 < b)
    (balance : -(z-y*d)/y^2 = -(k*y^4/z)*b*(z/y)*t) :
    t = (z-y*d)/b/(k*y^5) := by
  field_simp at balance ⊢
  linarith

/-- A term linear in y in Z disappears exactly, with b held fixed. -/
theorem linearTerm {Z : ℝ → ℝ} {y d : ℝ} (a : ℝ) (hZ : HasDerivAt Z d y) :
    HasDerivAt (fun x => Z x + a*x) (d+a) y ∧
    (Z y + a*y) - y*(d+a) = Z y - y*d := by
  constructor
  · convert hZ.add ((hasDerivAt_id' y).const_mul a) using 1
    ring
  · ring

/-- Apply the two tangent inequalities for convex Z at x < y.
A nondecreasing positive b cannot make the normalized duration increase. -/
theorem twoFrequencies {x y zx zy dx dy bx by' : ℝ}
    (hx : 0 ≤ x) (hxy : x < y)
    (left : zx + dx*(y-x) ≤ zy) (right : zy + dy*(x-y) ≤ zx)
    (stable : 0 < zy - y*dy) (hb : 0 < bx) (hinc : bx ≤ by') :
    (zy - y*dy)/by' ≤ (zx - x*dx)/bx := by
  have slopes : dx ≤ dy := by
    apply le_of_mul_le_mul_right _ (sub_pos.mpr hxy)
    linarith
  have num : zy - y*dy ≤ zx - x*dx := by
    linarith [mul_le_mul_of_nonneg_left slopes hx]
  exact (div_le_div_of_nonneg_left stable.le hb hinc).trans
    (div_le_div_of_nonneg_right num hb.le)

/-- A paired sum of the high and low frequency readings with the same
positive weights inherits a pointwise bound on the ratio. -/
theorem weightedBound {ι : Type*} (s : Finset ι) (w low high : ι → ℝ) (c : ℝ)
    (hw : ∀ i ∈ s, 0 ≤ w i)
    (h : ∀ i ∈ s, high i ≤ c * low i)
    (pos : 0 < ∑ i ∈ s, w i * low i) :
    (∑ i ∈ s, w i * high i) / (∑ i ∈ s, w i * low i) ≤ c := by
  rw [div_le_iff₀ pos, Finset.mul_sum]
  refine Finset.sum_le_sum ?_
  intro i hi
  rw [mul_left_comm c (w i)]
  exact mul_le_mul_of_nonneg_left (h i hi) (hw i hi)

end FrequencySweep
