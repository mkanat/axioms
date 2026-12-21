import Mathlib.Basic.Real.Basic
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.LinearCombination
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

/-! Conditional algebra for a moving weak source. The signed square
is positive for a timelike step. No continuity or wave claims here. -/
set_option autoImplicit false
noncomputable section
namespace SixReadings

def atShare (a p c z : ℝ) := a - 2*p*z + c*z^2
def radius (a p c : ℝ) := p^2/c-a
def whole (s q c : ℝ) := 2*q^2/c-s
def extractP (a b c : ℝ) := (a-b+c)/2
def extractQ (a b m n : ℝ) := ((m-n)-(a-b))/2

theorem recoverP (a p c : ℝ) :
    extractP a (atShare a p c 1) c = p := by
  unfold extractP atShare
  ring

theorem recoverQ (a p c m q : ℝ) :
    extractQ a (atShare a p c 1) m (atShare m (p+q) c 1) = q := by
  unfold extractQ atShare
  ring

theorem positive {a b c : ℝ} (ha : 0 ≤ a) (hb : b < 0) (hc : 0 < c) :
    0 < radius a (extractP a b c) c := by
  unfold radius extractP
  rw [sub_pos, lt_div_iff₀ hc]
  nlinarith [sq_nonneg (c-a),sq_pos_of_neg hb]

theorem rescale (a p c z k t : ℝ) :
    atShare a p c (z+k*t) =
    atShare (atShare a p c z) (k*(p-c*z)) (k^2*c) t := by
  unfold atShare
  ring

theorem sameDistance (a p c z k : ℝ) (hc : c ≠ 0) (hk : k ≠ 0) :
    radius (atShare a p c z) (k*(p-c*z)) (k^2*c) = radius a p c := by
  unfold radius atShare
  field_simp
  ring

theorem sameTrip (s q c k : ℝ) (hc : c ≠ 0) (hk : k ≠ 0) :
    whole s (k*q) (k^2*c) = whole s q c := by
  unfold whole
  field_simp

theorem inSourceFrame (t r u x k : ℝ) (hk : k ≠ 0) :
    radius (t^2-r^2) (k*t) (k^2) = r^2 ∧
    whole (u^2-x^2) (k*u) (k^2) = u^2+x^2 := by
  unfold radius whole
  constructor <;> field_simp <;> ring

theorem front (a p c z : ℝ) (hc : c ≠ 0) (h : atShare a p c z = 0) :
    (p-c*z)^2=c*radius a p c := by
  unfold atShare at h
  unfold radius
  rw [mul_sub, mul_div_cancel₀ _ hc]
  linear_combination c*h

-- At a receiver, d is the scalar product of the source velocity
-- and the relative position extrapolated to this mark.
theorem denominator (d speed2 range2 : ℝ) :
    (-d)^2-(1-speed2)*(-range2)=d^2+(1-speed2)*range2 := by ring

theorem byHand :
    let a : ℝ := 19/25
    let b : ℝ := -11/25
    let c : ℝ := 16/25
    radius a (extractP a b c) c = (3/4)^2 ∧
    whole 1 (extractQ a b (144/25) (64/25)) c = 17/8 := by
  dsimp [radius, extractP, whole, extractQ]
  constructor <;> norm_num

end SixReadings
