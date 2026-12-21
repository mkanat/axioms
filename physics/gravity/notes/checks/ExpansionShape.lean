import Mathlib.Basic.Real.Basic
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

/-! Algebraic steps in the two shape tests. The expansion law and
the differential and integral arguments are external to these lemmas. -/

set_option autoImplicit false
namespace ExpansionShape

/-- The second derivative of the numerator of the growth rate
comparison, with positive denominators cleared. -/
theorem speedSign (u t : ℝ) (hu : 0 ≤ u) (hv : u ≤ 1) :
    0 ≤ u * ((5*(1-u) + 12*u*t^2)*(1-u+u*t^2) -
      3*u*t^2*(5*(1-u)+4*u*t^2)) := by
  have h : 0 ≤ 1-u := by linarith
  convert show 0 ≤ u*(1-u)*(5*(1-u)+2*u*t^2) by positivity using 1
  ring

/-- The corresponding derivative when comparing with radiation. -/
theorem radiationSign (u t : ℝ) (hu : 0 ≤ u) (hv : u ≤ 1) :
    u*t^2*(5*(1-u)+4*u*t^2) ≤ (3*(1-u)+4*u*t^2)*(1-u+u*t^2) := by
  have h : 0 ≤ 1-u := by linarith
  have k : 0 ≤ (1-u)*(3*(1-u)+2*u*t^2) := by positivity
  linarith only [k]

/-- The proposed lower limit s on the population mean m gives
a nonnegative initial derivative. d is the mean of u(5-u). -/
theorem start (s m d : ℝ) (hs : 0 ≤ s) (hm : s ≤ m) (hd : 4*m ≤ d) :
    4*s*(3+m) ≤ d*(3+s) := by
  nlinarith [mul_le_mul_of_nonneg_right hd hs]

/-- A convex squared rate cannot have a middle excess over an affine
comparison if it is below it on both sides. -/
theorem middle (l m h a b c k r : ℝ)
    (hr : 0 ≤ r) (ht : r ≤ 1) (hk : 0 ≤ k)
    (shape : m ≤ (1-r)*l+r*h) (affine : b = (1-r)*a+r*c)
    (left : k*l ≤ a) (right : k*h ≤ c) : k*m ≤ b := by
  calc
    k*m ≤ k*((1-r)*l+r*h) := mul_le_mul_of_nonneg_left shape hk
    _ = (1-r)*(k*l) + r*(k*h) := by ring
    _ ≤ (1-r)*a+r*c := add_le_add
      (mul_le_mul_of_nonneg_left left (by linarith))
      (mul_le_mul_of_nonneg_left right hr)
    _ = b := affine.symm

/-- The reciprocal square root of a weighted arithmetic mean
is at most the corresponding mean of reciprocal square roots.
All denominators in the hypothesis are cleared. -/
theorem convexResponse (x y v a b : ℝ)
    (hx : 0 < x) (hy : 0 < y) (hv : 0 < v) (ha : 0 < a) (hb : 0 < b)
    (bound : v^2*(a*y^2+b*x^2) ≤ (a+b)*x^2*y^2) :
    (a+b)*v ≤ a*x+b*y := by
  have hgap : 0 ≤ a*b*(x-y)^2*(a*x^2+2*a*x*y+2*b*x*y+b*y^2) := by
    positivity
  have h : ((a+b)*v)^2*(a*y^2+b*x^2) ≤ (a*x+b*y)^2*(a*y^2+b*x^2) := by
    linarith only [mul_le_mul_of_nonneg_left bound (sq_nonneg (a+b)), hgap]
  have h2 := le_of_mul_le_mul_right h (by positivity)
  by_contra! hlt
  have h3 : 0 < (a+b)*v+(a*x+b*y) := by positivity
  nlinarith [mul_pos (sub_pos.mpr hlt) h3]

end ExpansionShape
