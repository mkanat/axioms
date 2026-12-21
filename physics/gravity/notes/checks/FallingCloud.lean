import Mathlib.Basic.Real.Basic
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

/-! Collapse of marginally bound spherical dust. Only the algebraic
implications of the proposed rules are proved here. -/

set_option autoImplicit false
noncomputable section
namespace FallingCloud

/-- X is radius cubed, W is the positive rate of loss of X.
Physical use stops before a focus or crossing. -/
def step (m h : ℚ) (p : ℚ × ℚ) : ℚ × ℚ :=
  (p.1 - h*p.2 + (9/2)*m*h^2, p.2 - 9*m*h)

def record (m u : ℚ) : ℚ × ℚ := ((9/2)*m*u^2, 9*m*u)

theorem countdown (m u h : ℚ) :
    step m h (record m u) = record m (u-h) := by
  unfold step record
  apply Prod.ext <;> dsimp <;> ring

theorem compose (m h k : ℚ) (p : ℚ × ℚ) :
    step m k (step m h p) = step m (h+k) p := by
  unfold step
  apply Prod.ext <;> dsimp <;> ring

theorem square (m h : ℚ) (p : ℚ × ℚ) :
    (step m h p).2^2 - 18*m*(step m h p).1 = p.2^2 - 18*m*p.1 := by
  unfold step
  dsimp
  ring

theorem recover (m h : ℚ) (p : ℚ × ℚ) :
    (step m h p).1 + (step m (-h) p).1 - 2*p.1 = 9*m*h^2 := by
  unfold step
  dsimp
  ring

theorem markerScale (m u : ℚ) (hu : u ≠ 0) :
    (step m 1 (record m u)).1 = ((u-1)/u)^2*(record m u).1 := by
  rw [countdown]
  unfold record
  dsimp
  field_simp

theorem cubeOrder (x y : ℝ) : x^3 ≤ y^3 ↔ x ≤ y := by
  have inc : ∀ a b : ℝ, a < b → a^3 < b^3 := by
    intro a b h
    have pos : 0 < b^2+a*b+a^2 := by
      nlinarith [sq_pos_of_pos (sub_pos.mpr h), sq_nonneg (a+b)]
    nlinarith [mul_pos (sub_pos.mpr h) pos]
  constructor
  · intro h
    exact le_of_not_gt (fun g => not_lt_of_ge h (inc _ _ g))
  · intro h
    rcases h.eq_or_lt with e|lt
    · rw [e]
    · exact (inc x y lt).le

/-- A receiver in the uniform cloud can decide if the wavefront
has arrived by operations on the three cubes alone. -/
theorem signal (a b c : ℝ) (ha : 0 < a) (hb : 0 ≤ b) (hc : 0 ≤ c) :
    b+c ≤ a ↔ 27*a^3*b^3*c^3 ≤ (a^3-b^3-c^3)^3 := by
  have p : 0 < a^2+b^2+c^2+a*b+a*c-b*c := by
    nlinarith [sq_pos_of_pos ha, sq_nonneg (b-c), sq_nonneg b, sq_nonneg c,
      mul_nonneg ha.le hb, mul_nonneg ha.le hc]
  have fact : a^3-b^3-c^3-3*a*b*c =
      (a-(b+c))*(a^2+b^2+c^2+a*b+a*c-b*c) := by ring
  rw [show 27*a^3*b^3*c^3 = (3*a*b*c)^3 by ring, cubeOrder,
    ← sub_nonneg (b := 3*a*b*c), fact, mul_nonneg_iff_of_pos_right p, sub_nonneg]

theorem exterior (u m : ℝ) (hu : 0 < u) (hm : 0 < m) :
    (2*m)^3 < (9/2)*m*u^2 ↔ 4*m < 3*u := by
  have p : 0 < m*(3*u+4*m)/2 := by positivity
  have fact : (9/2)*m*u^2-(2*m)^3 = (3*u-4*m)*(m*(3*u+4*m)/2) := by ring
  rw [← sub_pos, fact, mul_pos_iff_of_pos_right p, sub_pos]

theorem lastSignal (a c : ℝ) :
    (2*c)^3 < (a-c)^3 ↔ (3*c)^3 < a^3 := by
  rw [← not_le, cubeOrder, ← not_le (b := (3*c)^3), cubeOrder]
  constructor <;> intro h <;> linarith

/-- Readings of the central mechanism on successive round trips.
Use only j < x. Subtract the emission reading. -/
def echo (K x j : ℝ) : ℝ := K*(x^3-(x-j)^3)

theorem thirdDifference (K x j : ℝ) :
    echo K x (j+3) - 3*echo K x (j+2) + 3*echo K x (j+1) - echo K x j =
      6*K := by
  unfold echo
  ring

theorem inverse (K x : ℝ) :
    let a := echo K x 1
    let b := echo K x 2
    2*a-b = 6*K*(x-1) ∧ 12*K^2-6*b*K+(2*a-b)^2 = 0 ∧
      echo K x 3 = 3*(b-a)+6*K := by
  dsimp [echo]
  refine ⟨?_, ?_, ?_⟩ <;> ring

theorem smaller (K x : ℝ) (hK : 0 < K) (hx : 2 < x) :
    4*K < echo K x 2 := by
  unfold echo
  rw [mul_comm 4 K]
  apply (mul_lt_mul_iff_right₀ hK).2
  nlinarith [sq_nonneg (x-2)]

theorem unique (a b K J : ℝ) (hk : 4*K < b) (hj : 4*J < b)
    (ek : 12*K^2-6*b*K+(2*a-b)^2 = 0)
    (ej : 12*J^2-6*b*J+(2*a-b)^2 = 0) : K = J := by
  have z : (K-J)*(12*(K+J)-6*b) = 0 := by nlinarith
  rcases mul_eq_zero.mp z with h|h <;> linarith

end FallingCloud
