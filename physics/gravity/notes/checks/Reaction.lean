import Mathlib.Basic.Real.Basic
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.LinearCombination
import Mathlib.Tactic.Ring

/-!
Balances in a finite weak step. Variables stand for scalar entries.
The assumptions on motion and the physical use of the balances are
separate from these identities.
-/
set_option autoImplicit false
noncomputable section
namespace Reaction

/-- The velocity midpoint gives the kinetic work identity for each component. -/
lemma kinetic (x y v w : ℝ) (move : y-x=(w+v)/2) :
    (w^2-v^2)/2 = (y-x)*(w-v) := by
  rw [move]
  ring

/-- Multiplying by the sum of the positions allows an exact change of
the inverse radius even when the initial and final radii are equal. -/
lemma inward (r s M : ℝ) (hr : r ≠ 0) (hs : s ≠ 0) (h : r+s ≠ 0) :
    -(M/(r*s*(r+s)))*(s^2-r^2) = M/s-M/r := by
  field_simp
  ring

/-- Symmetrize the work on one pair of axes. Summing a symmetric
trace-free table against the discarded trace gives zero. -/
lemma symmetric (x₁ y₁ x₂ y₂ : ℝ) :
    ((y₁-x₁)*(y₂+x₂)+(y₂-x₂)*(y₁+x₁))/2 = y₁*y₂-x₁*x₂ := by
  ring

/-- Change of one angular component. Acceleration is -a(x+y)-2g F with
F the wave table applied to the midpoint. -/
lemma torque (x y v w z t u r a g F G : ℝ)
    (m : y-x=(w+v)/2) (n : t-z=(r+u)/2)
    (p : w-v= -a*(x+y)-2*g*F) (q : r-u= -a*(z+t)-2*g*G) :
    y*r-t*w - (x*u-z*v) = -g*((x+y)*G-(z+t)*F) := by
  linear_combination ((v+w)/2) * (-n) + ((u+r)/2) * m +
    ((x+y)/2) * q - ((z+t)/2) * p

def second (x y z : ℝ) := z - 2*y + x
def close (u v a b : ℝ) := u*b-v*a

/-- One multiplication in the contraction, or in the alternating sum for
angular momentum. There is an exact endpoint difference. -/
lemma exchange (u v w a b c : ℝ) :
    v*second a b c = second u v w*b + close v w b c - close u v a b := by
  unfold close second
  ring

/-- If the change of mechanical energy is the work of the proposed
response, the energy after adding the endpoint term can only decrease. -/
lemma power (u v w a b c e f g : ℝ)
    (shape : second u v w = b) (work : f-e= -g*v*second a b c) :
    (f+g*close v w b c) - (e+g*close u v a b) = -g*b^2 := by
  have h := exchange u v w a b c
  rw [shape] at h
  linear_combination work - g * h

/-- Compare the totals on one isolated increment and on two equal increments
separated by one and two marks. The corresponding three output lists of
second differences have squared norms 6, 4, 14. -/
lemma tests (zero plus minus farPlus farMinus : ℝ)
    (one : zero=6)
    (adjacent : 2*zero+plus+minus=4)
    (gap : 2*zero+farPlus+farMinus=14) :
    plus+minus = -8 ∧ farPlus+farMinus=2 := by
  constructor <;> linarith

/-- If only the current and past increments enter a linear response with
these totals, even a linear ramp of increments does not give zero. -/
lemma past (s a d c l k : ℝ) (one : c=6)
    (adjacent : 2*c+l=4) (gap : 2*c+k=14)
    (now : s=a+2*d) :
    c*s+l*(a+d)+k*a=4*d := by
  have hl : l= -8 := by linarith
  have hk : k=2 := by linarith
  rw [one, hl, hk, now]
  ring

/-- The symmetric choice is the second difference of the second difference.
Its value on a cubic sequence vanishes. -/
lemma shape_response (a b c d e : ℝ) :
    second (second a b c) (second b c d) (second c d e)
      = a - 4*b + 6*c - 4*d + e := by
  unfold second
  ring

lemma cubic (a b c d x : ℝ) :
    let f := fun t : ℝ => a+b*t+c*t^2+d*t^3
    f (x-2) - 4*f (x-1) + 6*f x - 4*f (x+1) + f (x+2) = 0 := by
  dsimp
  ring

/-- Work in instantaneous radial and tangential axes. The trace
correction in the xy angular contraction cancels in the differences.
Here u, v are radial and tangential speed, p=M/r and k=M/r². -/
lemma angular (u v p k : ℝ) :
    (2*(u^2-v^2-p))*(-4*k*v)+(2*u*v)*(2*k*u)
      = 4*k*v*(2*v^2+2*p-u^2) := by
  ring

lemma ellipse (e : ℝ) :
    1+73*e^2/24+37*e^4/96 - (1-e^2)*(1+7*e^2/8) =
      19/6*e^2*(1+121*e^2/304) := by
  ring

/-- Bound the effect of an inexact radius calculation. Here d bounds
the difference between two trials and b bounds the residual at the input. -/
lemma short_step (d b y : ℝ) (lip : 6*y ≤ d) (tri : d ≤ y+b) :
    5*y ≤ b := by
  linarith

end Reaction
