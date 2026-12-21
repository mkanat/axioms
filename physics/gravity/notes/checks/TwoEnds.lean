import Mathlib.Basic.Real.Basic
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.LinearCombination
import Mathlib.Tactic.Ring

/-! Exact identities for the finite pair update. These lemmas check algebra
at fixed wave table, not the dynamics of sources, the mode interpretation
or the first-order replacement of neighboring steps by trials. -/

set_option autoImplicit false
noncomputable section
namespace TwoEnds

/-- Imaginary moment at lag one for one midpoint mode. -/
theorem lagOne (w s c e : ℝ) (rule : e*(1+c)=2*s) :
    w*s = w*e*(1+c)/2 := by
  linear_combination -w/2*rule

/-- The work in one pulse and the cross term in two consecutive
pulses fix the first imaginary moment. -/
theorem imaginary (k a b : ℝ) (diag : a=2*k) (edge : b = -k) :
    (a+b)/2 = k/2 := by linarith

/-- One skew product in the angular momentum of the squared shapes.
The symbols s,t,u,v are products in opposite orders, with signs. -/
theorem angularWave (s t u v : ℝ) :
    ((s+u)/2*(v-t) - (t+v)/2*(u-s)) = s*v-t*u := by ring

/-- On an old circular step let c be the cosine of the angle turned
by one body and b its tangent of half the angle. -/
theorem oldRatio (b c : ℝ) (hc : 0 < 1+c) (h : b^2*(1+c)=1-c) :
    c/((1+c)/2)=1-b^2 := by
  apply (div_eq_iff (show (1+c)/2 ≠ 0 by linarith)).mpr
  linarith

/-- W has plane trace h and traceless part with entries d,e,e,-d.
C=I-D. Work is written with the potential difference already factored. -/
def sq (x y : ℝ) := x^2+y^2
def form (d e h x y : ℝ) := (h/2+d)*x^2+2*e*x*y+(h/2-d)*y^2
def moment (d e x y : ℝ) := e*x^2-2*d*x*y-e*y^2

theorem energy (a b d e h x y X Y : ℝ)
    (law : a^2=1+b+h+d^2+e^2) :
    let v := a*X-(1-d)*x+e*y
    let t := a*Y+e*x-(1+d)*y
    let w := (1-d)*X-e*Y-a*x
    let u := -e*X+(1+d)*Y-a*y
    (sq w u-sq v t)/2 + b*(sq X Y-sq x y)/2 =
      form d e h x y - form d e h X Y := by
  dsimp only [sq,form]
  linear_combination (x^2+y^2-X^2-Y^2)/2*law

theorem torque (a d e x y X Y : ℝ) :
    let v := a*X-(1-d)*x+e*y
    let t := a*Y+e*x-(1+d)*y
    let w := (1-d)*X-e*Y-a*x
    let u := -e*X+(1+d)*Y-a*y
    X*u-Y*w-(x*t-y*v) = -(moment d e x y+moment d e X Y) := by
  dsimp only [moment]
  ring

/-- Each of the two independent anisotropy coefficients must vanish
in the work residual. Thus c cannot be adjusted in an anisotropic step. -/
theorem isotropicPart (c d e : ℝ) (h : d ≠ 0 ∨ e ≠ 0)
    (one : (c-1)*d=0) (two : (c-1)*e=0) : c=1 := by
  rcases h with hd | he
  · exact sub_eq_zero.mp ((mul_eq_zero.mp one).resolve_right hd)
  · exact sub_eq_zero.mp ((mul_eq_zero.mp two).resolve_right he)

theorem potential (M r s : ℝ) (hr : 0 < r) (hs : 0 < s) :
    2*M/(r*s*(r+s))*(s^2-r^2)/2=M/r-M/s := by
  have h := add_pos hr hs
  field_simp
  ring

/-- The two terms of the left side of the radius equation are
increasing. The linear denominators have been cleared. -/
theorem monotone (b f q t : ℝ) (hb : 0 < b) (hf : 0 ≤ f) (hq : 0 < q) (ht : q < t) :
    (b*q^2*(1+q)+f*q)*(1+t)<(b*t^2*(1+t)+f*t)*(1+q) := by
  have hp : 0 < t := hq.trans ht
  have a := mul_pos (mul_pos hb (sub_pos.mpr ht)) (add_pos hp hq)
  have c := mul_pos (mul_pos a (show 0 < 1+q by linarith)) (show 0 < 1+t by linarith)
  linarith only [c, mul_nonneg hf (sub_nonneg.mpr ht.le)]

/-- In axes at the middle angle, k=(r+s)L/M and j=(s-r)L/M
for a unit time step. c and d are cosine and sine of the half angle.
Multiply the change of the eccentricity vector by (a+1)c. -/
theorem apsidal (a k j c d : ℝ) (circle : c^2+d^2=1)
    (angle : k*(a^2-1)=4*a*c*d) :
    let sumx := (a+1)*k*d-2*c
    let sumy := -(a+1)*j*c
    let diffx := -(a-1)*j*d
    let diffy := (a-1)*k*c-2*d
    (a+1)*c*diffx = (a-1)*d*sumy ∧
    (a+1)*c*diffy = -(a-1)*d*sumx := by
  dsimp only
  constructor
  · ring
  · linear_combination (a^2-1)*k*circle + angle

end TwoEnds
