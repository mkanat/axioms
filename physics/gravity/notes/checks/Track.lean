import Mathlib.Basic.Real.Basic
import Mathlib.Tactic.LinearCombination
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

/-! Algebra of a pair of responses belonging to the ends of a moving
segment. The refinement and vacuum hypotheses, the moment argument and
the interpretation of the angular shares are separate. -/
set_option autoImplicit false
noncomputable section
namespace Track

def step (c old now f : ℝ) := 2*c*now - old + f

theorem stretched (c z f b : ℝ) :
    let h1 := f
    let h2 := step c 0 h1 (z*(b+f))
    let h3 := step c h1 h2 (z^2*b)
    let h4 := step c h2 h3 0
    h2 = 2*c*f+z*(b+f) ∧ h4-2*(2*c^2-1)*h2 = 2*c*z^2*b+z*(b+f) := by
  dsimp [step]
  constructor <;> ring

theorem halves (f b : ℝ) (h : 4*f = 2*f + (f+b)) (hu : f+b=1) :
    2*f=1 ∧ 2*b=1 := by
  constructor
  · linear_combination h + hu
  · linear_combination -h + hu

/-- At positive order r is four times 2^degree. These are differences
between two solutions agreeing through the preceding order. -/
theorem atOrder (r f b : ℝ) (hr : 4 < r)
    (hf : r*f=3*f+b) (hb : r*b=f+3*b) : f=0 ∧ b=0 := by
  have plus : f+b=0 := by
    have h : (r-4)*(f+b)=0 := by linear_combination hf+hb
    exact (mul_eq_zero.mp h).resolve_left (by linarith)
  have minus : f-b=0 := by
    have h : (r-2)*(f-b)=0 := by linear_combination hf-hb
    exact (mul_eq_zero.mp h).resolve_left (by linarith)
  constructor <;> linarith

theorem orderDet (r : ℝ) : (r-3)^2 - 1 = (r-4)*(r-2) := by ring

theorem sixth (a f b : ℝ) (hf : 8*f=3*f+b+a) (hb : 8*b=f+3*b-a) :
    f=a/6 ∧ b= -(a/6) := by constructor <;> linarith

/-- At a crossing x = s*v + (m-s)*n. Here u = |v|² and d = n·v. -/
theorem layer (m s u d : ℝ) :
    let p := m-(s*u+(m-s)*d)
    let a := m^2-(s^2*u+2*s*(m-s)*d+(m-s)^2)
    p^2-(1-u)*a = ((m-s)*(1-d))^2 := by
  dsimp
  ring

theorem uniqueLayer (m s t v : ℝ) (hv : v < 1) (hst : s < t)
    (h : m-s ≤ (m-t)+(t-s)*v) : False := by
  nlinarith [mul_pos (sub_pos.mpr hst) (sub_pos.mpr hv)]

/-- z is the translation factor, w its inverse, i = -a K₁.
    These are the responses after multiplication by a² − q². -/
theorem refineForward (c z w i : ℝ) (h : z*w=1) :
    2*c*(z-c+i)+z*((z-c+i)+(w-c-i)) = z^2-(2*c^2-1)+2*c*i := by
  linear_combination h

theorem refineBack (c z w i : ℝ) (h : z*w=1) :
    2*c*(w-c-i)+w*((z-c+i)+(w-c-i)) = w^2-(2*c^2-1)-2*c*i := by
  linear_combination h

/-- At the two initial updates the shell terms come directly from the two inputs. -/
theorem launch (c z w i : ℝ) (h : z*w=1) :
    step c 0 (z-c+i) (z*(w-c-i)) = z*(c-i) - ((2*c^2-1)-2*c*i) := by
  unfold step
  linear_combination h

/-- The difference of the two terms continues by the free recurrence. -/
theorem carry (c z a b d : ℝ) (hd : d=2*c*b-a) :
    step c (z*a-b) (z*b-d) 0 = z*d-(2*c*d-b) := by
  unfold step
  linear_combination -z*hd

/-- u is a squared speed, Q the squared spatial frequency, A a squared projection. -/
def contraction (l u Q A : ℝ) := (1+l)*(u*Q-A)+2*l*(1-u)*Q

theorem split (l u Q A : ℝ) :
    contraction l u Q A = (1+l)*(Q-A)+(l-1)*(1-u)*Q := by
  unfold contraction
  ring

theorem whole (u Q A : ℝ) :
    contraction 1 u Q A = 2*(Q-A) := by rw [split]; ring

theorem parallel (l e c u d : ℝ) (he : e ≠ 0) (hc : c ≠ 0)
    (hu : u ≠ 0) (hd : d ≠ 0) (h : 4*e*(1-l)*c*u/d^3 = 0) :
    l = 1 := by
  by_contra hne
  have h1 : 1-l ≠ 0 := sub_ne_zero.mpr (Ne.symm hne)
  exact div_ne_zero (mul_ne_zero (mul_ne_zero (mul_ne_zero
    (mul_ne_zero (by norm_num) he) h1) hc) hu) (pow_ne_zero _ hd) h

def shell (c k e p : ℝ) := c*e+k*p

theorem cancel (c k e f p q : ℝ) (he : e=f) (hp : p=q) :
    shell c k e p - shell c k f q = 0 := by rw [he,hp,sub_self]

theorem matchFirstMoments (t ein eout pin pout : ℝ) (ht : t ≠ 0)
    (h0 : ein-eout = 0) (h1 : t*(pin-pout) = 0) :
    ein=eout ∧ pin=pout :=
  ⟨sub_eq_zero.mp h0, sub_eq_zero.mp ((mul_eq_zero.mp h1).resolve_left ht)⟩

/-- A spatial response A times the unit matrix plus B times the
velocity dyad must give a local source at zero and nonzero projection. -/
theorem localWeight (A B u k : ℝ) (hu : u ≠ 0)
    (across : 2*A+B*u=k) (along : 2*A=k*(1-u)) :
    B=k ∧ 2*A=B*(1-u) := by
  have h : (B-k)*u = 0 := by linear_combination across - along
  have hb := sub_eq_zero.mp ((mul_eq_zero.mp h).resolve_right hu)
  exact ⟨hb, by rw [hb,along]⟩

/-- View a right-angle turn along the line of approach with one
of the incoming bodies at rest. Only the common final longitudinal
speed b enters the balance. -/
theorem oneRest (b w e f m : ℝ) (hb : b ≠ 0)
    (hw : w*(1+b^2) = 2*b)
    (he : e+m=f) (hp : w*e=b*f) :
    (1-b^2)*e=(1+b^2)*m := by
  apply sub_eq_zero.mp
  apply (mul_eq_zero.mp (show b*((1-b^2)*e-(1+b^2)*m) = 0 by
    linear_combination (1+b^2)*hp - b*(1+b^2)*he - e*hw)).resolve_left hb

theorem speedSquare (b w : ℝ) (hw : w*(1+b^2) = 2*b) :
    (1-w^2)*(1+b^2)^2=(1-b^2)^2 := by
  linear_combination -(w*(1+b^2)+2*b)*hw

theorem wholeFromBoost (l c g : ℝ) (hc : c*g=1)
    (h : 2*l=(1+l)*g*c) : l=1 := by
  linear_combination h+(1+l)*hc

end Track
