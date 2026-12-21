import Mathlib.Analysis.SpecialFunctions.Log.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.LinearCombination

/-! A comparison for a straight light path in a weak stationary field.
The triangle lengths are inputs. These are algebraic statements, not a
derivation of a physical Rule for light from geometry alone. -/
namespace Ray
set_option autoImplicit false
noncomputable section

def factor (r t a : ℝ) := (r+t+a)/(r+t-a)

/-- Walk a then b along a line. Put the source at horizontal
coordinate zero with squared perpendicular distance h. -/
theorem splitSquare (r t u x h a b : ℝ)
    (e : r^2=x^2+h) (f : t^2=(x+a)^2+h) (g : u^2=(x+a+b)^2+h) :
    (a+b)*t^2=b*r^2+a*u^2-a*b*(a+b) := by
  rw [e,f,g]
  ring

/-- The factor for the whole path equals the product for its pieces. -/
theorem join (r t u a b : ℝ)
    (h : (a+b)*t^2=b*r^2+a*u^2-a*b*(a+b))
    (l : 0<r+t-a) (m : 0<t+u-b) (n : 0<r+u-(a+b)) :
    factor r t a * factor t u b = factor r u (a+b) := by
  unfold factor
  rw [div_mul_div_comm,div_eq_div_iff (by positivity) (by positivity)]
  linear_combination -2*h

/-- Half a leg at a time works without choosing coordinates. -/
theorem half (r u t a : ℝ)
    (h : 2*t^2=r^2+u^2-2*a^2)
    (l : 0<r+t-a) (m : 0<t+u-a) (n : 0<r+u-(a+a)) :
    factor r t a * factor t u a = factor r u (a+a) := by
  apply join r t u a a _ l m n
  linear_combination a*h

lemma larger (r t a : ℝ) (h : 0 < a) (l : 0 < r+t-a) :
    1 < factor r t a := by
  rw [factor,one_lt_div l]
  linarith

/-- If |t-r| ≤ a, the short-step ratio differs from 1 by a/r
at first order. No derivative or logarithm in the inequalities. -/
theorem bounds (r t a : ℝ) (h : 0 < a) (l : a < r)
    (lo : r-a ≤ t) (hi : t ≤ r+a) :
    a/r ≤ factor r t a - 1 ∧ factor r t a - 1 ≤ a/(r-a) := by
  have hr : 0<r := by linarith
  have p : 0<r+t-a := by linarith
  have e : factor r t a-1=2*a/(r+t-a) := by
    rw [factor, div_sub_one p.ne']
    congr 1
    ring
  rw [e,div_le_div_iff₀ hr p,div_le_div_iff₀ p (by linarith : 0<r-a)]
  constructor
  · nlinarith [mul_le_mul_of_nonneg_left hi h.le]
  · nlinarith [mul_le_mul_of_nonneg_left lo h.le]

lemma compare (x y : ℝ) (hx : 0<x) (hy : 0<y) (a b : ℕ) :
    a * Real.log x ≤ b * Real.log y ↔ x^a ≤ y^b := by
  rw [← Real.log_pow,← Real.log_pow,Real.log_le_log_iff (by positivity) (by positivity)]

/-- A far endpoint approximation follows from the exact denominator
before we take the limit. In units of emitter distance, l is the
light travel length and z is the forward projection of the source. -/
theorem distant (l r z : ℝ) (h : r^2=1+l^2-2*l*z)
    (hl : 0 < l) (hr : 0 < r) (hz : z < 1) :
    factor 1 r l=(1+r+l)*(l+r-1)/(2*l*(1-z)) := by
  have p : 0 < 1+r-l := by nlinarith [mul_lt_mul_of_pos_left hz hl]
  have q : 0 < 1-z := by linarith
  unfold factor
  rw [div_eq_div_iff p.ne' (by positivity)]
  linear_combination -(1+r+l)*h

end
end Ray
