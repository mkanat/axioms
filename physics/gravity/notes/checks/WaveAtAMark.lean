import Mathlib.Basic.Real.Basic
import Mathlib.Tactic.LinearCombination
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring

/-! A pulse acting in the two directions across its path.
The return condition for light is an assumption in this file. -/

set_option autoImplicit false
noncomputable section
namespace WaveAtAMark

def along (a b x y : ℝ) : ℝ := a*x*x + 2*b*x*y - a*y*y

theorem perpendicular (a b x y : ℝ) :
    along a b (-y) x = -along a b x y := by
  unfold along
  ring

theorem square (a b x y : ℝ) :
    let X := a*x + b*y
    let Y := b*x - a*y
    a*X + b*Y = (a^2 + b^2)*x ∧ b*X - a*Y = (a^2 + b^2)*y := by
  dsimp
  constructor <;> ring

theorem secondImpulse (a b x y m : ℝ) :
    let X := x + m*(a*x + b*y)
    let Y := y + m*(b*x - a*y)
    a*x + b*y - (a*X + b*Y) = -m*(a^2+b^2)*x ∧
    b*x - a*y - (b*X - a*Y) = -m*(a^2+b^2)*y := by
  dsimp
  constructor <;> ring

/-- Effect of one curvature-free step on either principal expansion. -/
theorem expansion (s : ℝ) (h : 0 < 1+s) :
    s/(1+s) ≤ s ∧ (s/(1+s) = s ↔ s = 0) := by
  rw [div_le_iff₀ h, div_eq_iff h.ne']
  constructor
  · nlinarith [sq_nonneg s]
  constructor
  · intro hv
    have hs : s*s = 0 := by nlinarith
    exact (mul_self_eq_zero.mp hs)
  · intro hv
    rw [hv]
    ring

/-- The scalar return condition if the front arrives d ticks after
emission, in a principal direction with eigenvalue k. -/
def echo (L k d t : ℝ) : Prop :=
  t * (t + d*(t-d)*k) = L^2 * (1+(t-d)*k)

/-- The two opposite kicks factor out of the observable product.
For d > 0 the sign of the second factor needs to be checked. -/
theorem productIdentity {L k d u v : ℝ}
    (hx : echo L k d u) (hy : echo L (-k) d v) :
    (u*v-L^2) * ((u+v)*(L^2+d^2) - 2*d*(u*v+L^2)) = 0 := by
  unfold echo at hx hy
  linear_combination (v-d)*(L^2-v*d)*hx + (u-d)*(L^2-u*d)*hy

theorem product {L k d u v : ℝ}
    (hx : echo L k d u) (hy : echo L (-k) d v)
    (hu : d < u) (hv : d < v) (hl : d*u < L^2) (hr : d*v < L^2) :
    u*v = L^2 := by
  have h : 0 < (u+v)*(L^2+d^2) - 2*d*(u*v+L^2) := by
    have a := mul_pos (sub_pos.mpr hu) (sub_pos.mpr hr)
    have b := mul_pos (sub_pos.mpr hv) (sub_pos.mpr hl)
    linarith
  exact sub_eq_zero.mp ((mul_eq_zero.mp (productIdentity hx hy)).resolve_right h.ne')

theorem difference {L k u v : ℝ}
    (hx : echo L k 0 u) (hy : echo L (-k) 0 v)
    (hu : 0 < u) (hv : 0 < v) :
    u-v = L^2*k := by
  unfold echo at hx hy
  have id : (u+v)*(u-v-L^2*k) = 0 := by linear_combination hx - hy
  exact sub_eq_zero.mp ((mul_eq_zero.mp id).resolve_left (add_pos hu hv).ne')

example : echo 12 (7/144) 0 16 ∧ echo 12 (-(7/144)) 0 9 ∧
    echo 12 (7/120) 1 16 ∧ echo 12 (-(7/120)) 1 9 := by
  unfold echo
  refine ⟨?_, ?_, ?_, ?_⟩ <;> ring

end WaveAtAMark
