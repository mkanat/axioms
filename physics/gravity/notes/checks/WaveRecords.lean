import Mathlib.Algebra.BigOperators.Field
import Mathlib.Basic.Real.Basic
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.LinearCombination
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring

/-! Finite identities in the proposed wave record and hold comparison.
The Fourier argument for the least possible loss, the laws of motion
and the statistical assumptions are separate. -/

set_option autoImplicit false
noncomputable section
namespace WaveRecords

/-- For finite support, the boundary difference sums to zero.
Variables ending in p are later and m earlier. -/
theorem midpoint (x xp ym y yp : ℝ) :
    (x+xp)/2*(yp-y) = x*(yp-ym)/2 + (xp*(yp-y)/2 - x*(y-ym)/2) := by
  ring

theorem byParts (xm x xp ym y yp : ℝ) :
    x*(yp-2*y+ym) = (xp-2*x+xm)*y + (x*yp-xp*y) - (xm*y-x*ym) := by
  ring

/-- For a current comparison x against y, the new change depends
on the preceding comparison s against t and the current values.
The reversed response uses the test and source interchanged. -/
theorem split (x y s t : ℝ) :
    x*(t-y) - y*(s-x) = x*t-y*s := by ring

theorem response (x y s t : ℝ) :
    x*(t-y) + y*(s-x) = -(x-s)*(y-t)+(s*t-x*y) := by ring

theorem overlap (x y previousX previousY : ℝ) :
    (y-x)*((previousX+previousY)/2-(x+y)/2) =
      (y*(previousY-y) - x*(previousX-x))/2 +
        (y*previousX-x*previousY)/2 := by ring

/-- Pairing one old pulse with the next arriving one may decrease
the loss. This example uses a gap of two ticks. -/
theorem recovery (x : ℝ) :
    x^2 + (x/3)^2 - 2*x*(x/3)/3 = 8*x^2/9 := by ring

/-- Absolute value of the lag 2k+2 coefficient, in units of
the diagonal coefficient. -/
def weight (k : ℕ) : ℝ := 1/((2*(k:ℝ)+2)^2-1)

theorem sumWeight (n : ℕ) :
    ∑ k ∈ Finset.range n, weight k = (1-1/(2*(n:ℝ)+1))/2 := by
  induction n with
  | zero => simp
  | succ n ih =>
    rw [Finset.sum_range_succ, ih]
    unfold weight
    push_cast
    have h : (2*(n:ℝ)+2)^2-1 = (2*(n:ℝ)+1)*(2*(n:ℝ)+3) := by ring
    rw [h]
    field_simp
    ring

/-- Two sides of a row in one parity group. -/
theorem row (p q : ℕ) :
    1/((p:ℝ)+q+1) ≤ 1 - ∑ k ∈ Finset.range p, weight k -
      ∑ k ∈ Finset.range q, weight k := by
  rw [sumWeight, sumWeight]
  field_simp
  nlinarith [sq_nonneg ((p:ℝ)-q)]

theorem pairBound (x y w : ℝ) (hw : 0 ≤ w) :
    -w*(x^2+y^2) ≤ -2*w*x*y := by
  linarith only [mul_nonneg hw (sq_nonneg (x-y))]

theorem crossBound (x y w s : ℝ) (hw : 0 ≤ w) (hs : w ≤ s) :
    |2*w*x*y| ≤ s*(x^2+y^2) := by
  have h := mul_le_mul_of_nonneg_right hs (add_nonneg (sq_nonneg x) (sq_nonneg y))
  rw [abs_le]
  constructor <;> linarith only [h, mul_nonneg hw (sq_nonneg (x-y)),
    mul_nonneg hw (sq_nonneg (x+y))]

/-- Combine the two estimates, using energy a before the diagonal
bound, loss L after it, and c for the signed cross term. -/
theorem relative (a L c n s : ℝ) (hn : 0 ≤ n) (hs : 0 ≤ s)
    (self : a ≤ n*L) (cross : |c| ≤ n*s*a) :
    |(L+c)-L| ≤ n^2*s*L := by
  rw [add_sub_cancel_left]
  exact cross.trans ((mul_le_mul_of_nonneg_left self (mul_nonneg hn hs)).trans_eq
    (by ring))

/-- A larger absolute projection in each parity excludes equality
of squared contrasts at any common frequency. -/
theorem projections (s t a b c d : ℝ)
    (odd : |s*c| < |s*a|) (even : |t*d| < |t*b|) :
    c^2+d^2 < a^2+b^2 := by
  rw [abs_mul, abs_mul s] at odd
  rw [abs_mul, abs_mul t] at even
  have u := lt_of_mul_lt_mul_left odd (abs_nonneg s)
  have v := lt_of_mul_lt_mul_left even (abs_nonneg t)
  nlinarith [abs_nonneg c, abs_nonneg d, sq_abs c, sq_abs d, sq_abs a, sq_abs b]

/-- A diagonal adjustment of the one-step response cancels
the effect of a steady input precisely for this coefficient. -/
theorem steady (d k : ℝ) (h : ∀ a : ℝ, d*a+k*a = 0) : d = -k := by
  linarith [h 1]

end WaveRecords
