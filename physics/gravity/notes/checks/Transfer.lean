import Mathlib.Basic.Real.Basic
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.LinearCombination
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring

/-! A change between two particle momenta, in the low-speed approximation.
Input from matter physics includes the two amplitudes and their response to
a small strain. t is the squared length of the
momentum transfer in units of the incident momentum. -/

set_option autoImplicit false

namespace Gravity.Transfer

/-- If the first-order mixing angle is V divided by the energy difference,
taking the difference before squaring removes the apparent pole. One
projection of the stress is enough for this identity. -/
theorem mixing (initial final V de angular binding : ℝ) (h : angular * de = V) :
    de * (binding + angular*final - angular*initial) =
    V * (final-initial) + de*binding := by
  linear_combination (final-initial)*h

/-- For x the outgoing to incident momentum ratio and u the cosine between
them, the norm of the trace-free stress splits into two nonnegative pieces.
f is the shape of the potential and g its negative slope. -/
theorem squares (x u f g : ℝ) :
    let t := 1+x^2-2*x*u
    let w := 1-x^2
    f^2*(1+x^4-2*x^2*u^2) - 2*f*w*g*((x*u-x^2)^2-(1-x*u)^2)
      + w^2*g^2*t^2 - (w*(f+t*g))^2/3 =
      2*x^2*(1-u^2)*f^2 + 2/3*w^2*(f+t*g)^2 := by
  dsimp
  ring

/-- Positive mixtures of screening factors can only reduce this norm
relative to the unscreened expression. The two input bounds express the
bounds on the potential and its slope separately. -/
theorem ceiling (t f g a b : ℝ) (ht : 0 ≤ t) (hf : 0 ≤ f) (hg : 0 ≤ g)
    (ha : 0 ≤ a) (hb : 0 ≤ b) (p : t*f ≤ 1) (q : t^2*g ≤ 1) :
    t^2*(a*f^2 + b*(f+t*g)^2) ≤ a + 4*b := by
  have h1 : (t*f)^2 ≤ 1 := by nlinarith [mul_nonneg ht hf]
  have h2 : (t*(f+t*g))^2 ≤ 4 := by
    have h : t*(f+t*g) ≤ 2 := by linarith only [p,q]
    have hn : 0 ≤ t*(f+t*g) := by positivity
    nlinarith
  linarith only [mul_le_mul_of_nonneg_left h1 ha, mul_le_mul_of_nonneg_left h2 hb]

/-- In a single screened term, write D for t plus y. After removing the
angular Jacobian the expression is a sum of five powers of 1/D. -/
theorem integrand (x D y : ℝ) (hD : D ≠ 0) :
    let R := 1+x^2+y
    let W := 1-x^2
    (3/2) * ((2*x^2-(R-D)^2/2)/D^2 + 2/3*W^2*(1/D+(D-y)/D^2)^2) =
      -3/4 + (3*R)/(2*D) + (3*x^2-3*R^2/4+4*W^2)/D^2 -
      4*W^2*y/D^3 + W^2*y^2/D^4 := by
  dsimp
  field_simp
  ring

/-- Each screened term satisfies both bounds. The inequalities are linear
in f and g, so any convex combination satisfies them too. -/
theorem one_term (t y : ℝ) (ht : 0 < t) (hy : 0 ≤ y) :
    t*(1/(t+y)) ≤ 1 ∧ t^2*(1/(t+y)^2) ≤ 1 := by
  constructor <;> field_simp <;> nlinarith

/-- At the integration limits D = p+y and D = m+y, the nonlogarithmic
part of the primitive can be evaluated one end at a time. -/
theorem endpoint (p m y : ℝ) (hp : p+y ≠ 0) :
    let D := p+y
    (-3)*D/4 - (4*p*m-3*D*(m+y)/4)/D + 2*p*m*y/D^2 - p*m*y^2/(3*D^3) =
      -3*(p-m)/4 - 4*m + y*m*(18*p^2+29*p*y+12*y^2)/(3*D^3) := by
  dsimp
  field_simp
  ring

theorem limits (x y : ℝ) :
    let p := (1+x)^2
    let m := (1-x)^2
    p*m = (1-x^2)^2 ∧
    3*x^2-3*(1+x^2+y)^2/4 = -3*(p+y)*(m+y)/4 ∧
    (-3*(p-m)/4-4*m)-(-3*(m-p)/4-4*p) = 10*x := by
  dsimp
  exact ⟨by ring, by ring, by ring⟩

end Gravity.Transfer
