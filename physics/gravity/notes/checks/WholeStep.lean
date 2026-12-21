import Mathlib.Basic.Real.Basic
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.LinearCombination
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

/-! Algebra used in the gravity notes on the two squares. The hypotheses
about waves, conservation, velocities and sources are separate. -/
set_option autoImplicit false
noncomputable section
namespace WholeStep

theorem records (ta tb tm r : ℝ) (h : 4*tm^2+r^2=2*ta^2+2*tb^2) :
    r^2=2*ta^2+2*tb^2-4*tm^2 := by linarith

theorem echoes (t x a b : ℝ) (h : a*b = 1) :
    ((a*(t+x)+b*(t-x))/2)^2-((a*(t+x)-b*(t-x))/2)^2=t^2-x^2 := by
  calc
    _ = a*b*(t^2-x^2) := by ring
    _ = _ := by rw [h, one_mul]

theorem echoCrossing (t x w : ℝ) :
    ((t+x)-w*(t-x))*((t-x)-w*(t+x)) =
    (1+w^2)*(t^2-x^2)-2*w*(t^2+x^2) := by ring

theorem ordinary (t x y z : ℝ) :
    2*(-t)^2+(-t^2+x^2+y^2+z^2) = t^2+x^2+y^2+z^2 := by ring

def loss (l dotv vv : ℝ) := (1+l)*dotv^2+l*vv

theorem inMotion (l t x y z v g : ℝ) (h : g^2*(1-v^2)=1) :
    loss l (g*(-t+v*x)) (-t^2+x^2+y^2+z^2) =
    (g*(t-v*x))^2+l*((g*(x-v*t))^2+y^2+z^2) := by
  unfold loss
  linear_combination l*(t^2-x^2)*h

theorem reciprocal (l u : ℝ) : loss l u (-1) = loss l (-u) (-1) := by
  unfold loss
  ring

theorem pressure (l e s : ℝ) :
    (1+l)*e+l*(s-e) = e+l*s := by ring

theorem trace (l e s : ℝ) :
    (1+l)*(s-e)-4*l*(s-e)=(1-3*l)*(s-e) := by ring

theorem doubleTrace (t e m : ℝ) :
    (2*t-e*m)-e*((-2*m)/2)=2*t := by ring

theorem transverse (l xx yy : ℝ) :
    ((1+l)*xx-l*(xx+yy))+((1+l)*yy-l*(xx+yy))=(1-l)*(xx+yy) := by ring

theorem noLongitudinal (l e tr : ℝ) :
    ((1+l)*e+l*tr)+2*((1+l)*(-e))+((1+l)*e-l*tr)=0 := by ring

theorem localSum (l acc lapE lapS : ℝ) :
    (1+l)*acc-l*(lapS-lapE)-((1+l)*lapS-3*l*(lapS-lapE)) =
    (1+l)*(acc-lapE)+(l-1)*(lapS-lapE) := by ring

theorem noDistantTrace (l s : ℝ) (nz : s ≠ 0) (h : (l-1)*s=0) : l=1 := by
  exact sub_eq_zero.mp ((mul_eq_zero.mp h).resolve_right nz)

-- The two directions differentiate commuting Fourier modes or
-- commuting formal differences. The shift can be arbitrary.
def discrepancy (x y xx xy yy : ℝ) :=
  2*x*y*xy-x^2*yy-y^2*xx

theorem shift (x y xx xy yy u v : ℝ) :
    discrepancy x y (xx+2*x*u) (xy+x*v+y*u) (yy+2*y*v)
    = discrepancy x y xx xy yy := by
  unfold discrepancy
  ring

theorem projectorAverage (s : ℝ) :
    s-2*(s/3)+(1/2:ℝ)*(2*s/15)=(2/5:ℝ)*s := by ring

-- j = angular momentum, h = pole amplitude. A dot is an independent
-- variable constrained by the corresponding product and loss rules.
theorem pitch (p k d f h j df dh dj : ℝ)
    (hd : d ≠ 0) (hh : h ≠ 0) (hw : d*h=4*k*p*f*j)
    (hdw : d*dh=4*k*p*(df*j+f*dj)) (hl : 5*k*dj = -2*d^2*p*f*h^2) :
    (df*h-f*dh)/h^2=(8/5:ℝ)*p^2*d*f^3 := by
  field_simp
  apply mul_left_cancel₀ hd
  linear_combination 5*df*hw - 5*f*hdw - 4*p*f^2*hl

theorem inverseSquare (p k d f h j df dj : ℝ)
    (hd : d ≠ 0) (hw : d*h=4*k*p*f*j)
    (hl : 5*k*dj = -2*d^2*p*f*h^2) (horb : 3*f*dj= -df*j)
    (hh : h ≠ 0) :
    24*p^2*d*f^3*h=5*df := by
  apply mul_left_cancel₀ (mul_ne_zero hd hh)
  linear_combination -5*df*hw - 20*k*p*f*horb + 12*p*f^2*hl
end WholeStep
