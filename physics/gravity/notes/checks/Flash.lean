import Mathlib.Analysis.Real.Sqrt
import Mathlib.Algebra.Order.BigOperators.Group.Finset
import Mathlib.Tactic.LinearCombination
import Mathlib.Tactic.Ring
import Mathlib.Tactic.FieldSimp

/-! A ray as source in the linear response. Scalar changes of step and
displacement refer to an arbitrary vector component. The trial path, free
motion, the crossing prescription and the first-order field are hypotheses. -/
noncomputable section
set_option autoImplicit false
open Finset

namespace Flash

/-- Work at fixed energy, so the rest strength contains a factor sqrt c.
H is the projected distance sqrt c * R. -/
lemma finite_energy (c q s h : ℝ) (hc : 0 < c) (hh : 0 < h) :
    (Real.sqrt c * (2*q^2/c-s)) / (h/Real.sqrt c) =
      (2*q^2-c*s)/h := by
  have hs := Real.sqrt_pos.mpr hc
  have hm := Real.sq_sqrt hc.le
  field_simp
  linear_combination (2*q^2-c*s) * hm

/-- The opening or closing front's vector expressed using X and u.
D is d - j and W is the projection of w on the arriving direction. -/
lemma direction (x u d y w n proj : ℝ) (hd : 0 < d+y)
    (hp : proj < 1) (hn : (d+y)*n = x-d*u+(d+y)*w) :
    (w-n)/(1-proj) = (d*u-x)/((d+y)*(1-proj)) := by
  have hm : 0 < 1-proj := by linarith
  field_simp
  linear_combination -hn

/-- Eliminate the interior derivative at both tips at once. B is one
half of C and J denotes each front. The weights may be 1 or 1-y.
f = 1 at a front and 0 at an ordinary cut. -/
lemma tip (j b f : ℝ) :
    j + (1-f)*2*b - b = j + (1-2*f)*b := by ring

/-- No logarithm remains in the change of step. In the displacement
one copy of the logarithm from the derivative cancels one of two from C. -/
lemma integrate (j k b e u logRatio f g y z : ℝ)
    (hf : (1-f)*y = 0) (hg : (1-g)*(1-z) = 0) :
    (1-y)*j+(1-z)*k + (1-z)*e-(1-y)*b + 2*u*logRatio +
      2*(1-f)*b - 4*u*logRatio =
    (1-y)*(j+(1-2*f)*b)+(1-z)*(k-(1-2*g)*e)-2*u*logRatio := by
  linear_combination 2*b*hf + 2*e*hg

/-- Splitting the ray at a common end makes equal and opposite front
contributions even at a cut in the receiver's step. -/
lemma split (h j u a b c : ℝ) :
    (h*j-2*u*(b-a)) + (h*(-j)-2*u*(c-b)) = -2*u*(c-a) := by ring

/-- The label change is along a null direction. In signature (-,+,+,+)
its square vanishes and its cross term gives the entire interior field. -/
lemma labels (dt x y z a b c k : ℝ) (unit : a^2+b^2+c^2 = 1) :
    -(dt-k)^2+(x-k*a)^2+(y-k*b)^2+(z-k*c)^2 =
    -dt^2+x^2+y^2+z^2 + 2*k*(dt-(a*x+b*y+c*z)) := by
  linear_combination k^2*unit

/-- A ray of weight p, seen in projection a. The term proportional to 4
is the change of C. The last term compares with the remnant at rest. -/
def part (r p a : ℝ) : ℝ :=
  (-2*p + 4*p*a)/(r*(1-a)) - 2*p*a/(r*(1-a))

lemma one (r p a : ℝ) (hr : 0 < r) (ha : a < 1) :
    part r p a = -(2*p)/r := by
  have : 0 < 1-a := by linarith
  unfold part
  field_simp
  ring

/-- For any finite list of rays the radial projection is independent of
the directions. Losing the stationary source contributes P/r. -/
theorem radial {ι : Type*} (s : Finset ι) (p a : ι → ℝ) (P r : ℝ)
    (sum : ∑ i ∈ s, p i = P)
    (hr : 0 < r) (ha : ∀ i ∈ s, a i < 1) :
    P/r + (∑ i ∈ s, part r (p i) (a i)) = -P/r := by
  have h : (∑ i ∈ s, part r (p i) (a i)) = ∑ i ∈ s, -(2*p i)/r :=
    sum_congr rfl (fun i hi => one r (p i) (a i) hr (ha i hi))
  simp only [h, div_eq_mul_inv, ← sum_mul, sum_neg_distrib, ← mul_sum, sum]
  ring
end Flash
