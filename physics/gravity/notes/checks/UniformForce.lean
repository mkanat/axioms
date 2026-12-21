import Mathlib.Basic.Real.Basic
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

/-! Motion and phase at a new mark in a uniform force.
The third entry is action per unit inertia. -/

set_option autoImplicit false
namespace UniformForce

structure State where
  z : ℝ
  v : ℝ
  I : ℝ

noncomputable def step (p : State) (a t : ℝ) : State :=
  ⟨p.z + p.v*t + a*t^2/2,
   p.v + a*t,
   p.I + (p.v^2/2 + a*p.z)*t + a*p.v*t^2 + a^2*t^3/3⟩

theorem join (p : State) (a t u : ℝ) :
    step (step p a t) a u = step p a (t+u) := by
  unfold step
  congr 1 <;> ring

theorem boundaryForm (p : State) (a t : ℝ) (ht : t ≠ 0) :
    (step p a t).I - p.I =
      ((step p a t).z - p.z)^2/(2*t) +
      a*t*((step p a t).z + p.z)/2 - a^2*t^3/24 := by
  unfold step
  dsimp
  field_simp
  ring

theorem riseAndFall (a T : ℝ) :
    step ⟨0,a*T,0⟩ (-a) (2*T) = ⟨0,-a*T,-a^2*T^3/3⟩ := by
  unfold step
  congr 1 <;> ring

/-- With identical endpoint derivatives, the remaining difference between
two additive segment actions can only be linear on integer durations. -/
theorem additiveOnTicks (f : ℕ → ℝ) (h : ∀ t u, f (t+u) = f t + f u) (n : ℕ) :
    f n = (n : ℝ)*f 1 := by
  induction n with
  | zero =>
    have hh := h 0 0
    simp at hh
    simp [hh]
  | succ n ih =>
    rw [h n 1, ih, Nat.cast_succ]
    ring

noncomputable def upper (p : State) (a g H k d : ℝ) : State :=
  let b := a*H/(2*k)-g
  step (step (step p b k) (-g) (H+2*d)) b k

noncomputable def lower (p : State) (a g H k d : ℝ) : State :=
  step (step (step p (-g) (k+d)) (a-g) H) (-g) (k+d)

theorem meet (p : State) (a g H k d : ℝ) (hk : k ≠ 0) :
    (upper p a g H k d).z = (lower p a g H k d).z ∧
    (upper p a g H k d).v = (lower p a g H k d).v := by
  unfold upper lower step
  dsimp
  constructor <;> field_simp <;> ring

set_option maxHeartbeats 2600000 in
/-- No assumption on the initial height or speed. The cubic coefficient
is stationary under small errors in the force holding up the reference. -/
theorem difference (p : State) (a g H k d : ℝ) (hk : k ≠ 0) :
    (lower p a g H k d).I - (upper p a g H k d).I =
      ((g^2-(a-g)^2)*H^3 +
       a*(12*g*d+6*g*k-6*a*d-4*a*k)*H^2 +
       a*g*(12*d^2+12*d*k+4*k^2)*H)/24 := by
  unfold upper lower step
  dsimp
  field_simp
  ring

theorem tickDefect (g H k d h : ℝ) (hk : k ≠ 0) :
    h^2*(2*(k+d)*g^2 - (2*k*(g*H/(2*k)-g)^2 + (H+2*d)*g^2))/24 =
    g^2*h^2*H*(2*k-H)/(48*k) := by
  field_simp
  ring

/-- A pulse with the same area and center, squeezed to its middle half. -/
noncomputable def squeezed (p : State) (b g k : ℝ) : State :=
  step (step (step p (-g) (k/4)) (2*b-g) (k/2)) (-g) (k/4)

theorem compareKick (p : State) (b g k : ℝ) :
    (squeezed p b g k).z = (step p (b-g) k).z ∧
    (squeezed p b g k).v = (step p (b-g) k).v ∧
    (step p (b-g) k).I - (squeezed p b g k).I =
      b*k^3*(4*b-3*g)/96 := by
  unfold squeezed step
  dsimp
  exact ⟨by ring, by ring, by ring⟩

theorem threeQuarters (g k : ℝ) :
    (3*g/4)*k^3*(4*(3*g/4)-3*g)/96 = 0 := by ring

/-- Linearity, normalization and agreement between one duration and its
two equal halves determine the first two moments of a scalar input. -/
theorem average (x y : ℝ)
    (linear : x = (x/2 + (1+x)/2)/2)
    (quadratic : y = (y/4 + (1+2*x+y)/4)/2) :
    x = 1/2 ∧ y = 1/3 := by
  constructor <;> linarith

noncomputable def action (x y a t : ℝ) : ℝ :=
  (y-x)^2/(2*t) + a*t*(x+y)/2 - a^2*t^3/24

/-- Translate the endpoint and the potential by the same accelerating
origin. After accounting for the scalar offset the phase change is
independent of the force on the packet. -/
theorem changeOfFrame (x y a b t : ℝ) (ht : t ≠ 0) :
    action x (y+b*t^2/2) a t - (action x y (a-b) t + a*b*t^3/6) =
    b*t*y + b^2*t^3/6 := by
  unfold action
  field_simp
  ring

/-- An additional rate that respects reflection and changes by the same
amount on all paths in an accelerated frame must be constant. -/
theorem onlyCommon (c : ℝ → ℝ)
    (symm : ∀ a, c (-a) = c a)
    (frame : ∀ a b, c a - c (a-b) = c 0 - c (-b)) (a : ℝ) :
    c a = c 0 := by
  have hh := frame a a
  rw [sub_self, symm] at hh
  linarith

/-- Using the mean of endpoint potentials
gives an equally covariant result if the scalar offset is sampled at
the endpoints of the same single step. -/
theorem endpointAverage (x y a b t : ℝ) (ht : t ≠ 0) :
    action x (y+b*t^2/2) a t + a^2*t^3/24 -
      (action x y (a-b) t + (a-b)^2*t^3/24 + a*b*t^3/4) =
    b*t*y + b^2*t^3/8 := by
  unfold action
  field_simp
  ring

end UniformForce
