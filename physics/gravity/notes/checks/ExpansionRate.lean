import Mathlib.Basic.Real.Basic
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.LinearCombination
import Mathlib.Tactic.Ring

/-! Finite calculations for source strength and material clocks.
The equations of motion and the astronomical inferences are assumptions. -/

set_option autoImplicit false
namespace ExpansionRate

/-- D is the change in density in suitable units. Subdivision adds
changes. Multiplying both rates by k multiplies the change by k. -/
theorem linear (D : ℝ → ℝ → ℝ)
    (cut : ∀ a b c, 0 < a → a < b → b < c → D a c = D a b + D b c)
    (scale : ∀ a b k, 0 < a → a < b → 0 < k → D (k*a) (k*b) = k*D a b)
    (a b : ℝ) (ha : 0 < a) (hab : a < b) :
    D a b = (b-a)*D 1 2 := by
  have hb : 0 < b := by linarith
  have da := scale 1 2 a (by norm_num) (by norm_num) ha
  have db := scale 1 2 b (by norm_num) (by norm_num) hb
  rw [mul_one, mul_comm a 2] at da
  rw [mul_one, mul_comm b 2] at db
  have left := cut a b (2*b) ha hab (by linarith)
  have right := cut a (2*a) (2*b) ha (by linarith) (by linarith)
  rw [db] at left
  rw [da, scale a b 2 ha hab (by norm_num)] at right
  linarith

/-- Requiring the weight to lie between the two rates gives these
bounds on D without any division. Only two more pairs are needed. -/
theorem factor (D : ℝ → ℝ → ℝ)
    (form : ∀ a b, 0 < a → a < b → D a b = (b-a)*D 1 2)
    (bounds : ∀ a b, 0 < a → a < b →
      a*D a b ≤ b^2-a^2 ∧ b^2-a^2 ≤ b*D a b) : D 1 2 = 2 := by
  have hp : 0 < D 1 2 := by
    linarith [(bounds 1 2 (by norm_num) (by norm_num)).2]
  apply le_antisymm
  · by_contra! he
    have h : 1 < D 1 2 / 2 := by linarith
    have ht := (bounds 1 _ (by norm_num) h).1
    rw [form 1 _ (by norm_num) h] at ht
    nlinarith [sq_pos_of_pos (sub_pos.mpr he)]
  · by_contra! he
    have h : D 1 2 / 2 < 1 := by linarith
    have g : 0 < D 1 2 / 2 := by linarith
    have ht := (bounds _ 1 g h).2
    rw [form _ 1 g h] at ht
    nlinarith [sq_pos_of_pos (sub_pos.mpr he)]

theorem mean (a b w : ℝ) (hab : a < b)
    (law : w*((b-a)*2) = b^2-a^2) : w = (a+b)/2 := by
  have h : (b-a)*(w-(a+b)/2) = 0 := by linear_combination law/2
  exact sub_eq_zero.mp ((mul_eq_zero.mp h).resolve_left (sub_ne_zero.mpr hab.ne'))

/-- x,y,z are inverse volumes in ascending order. The two work
equations are in energy per volume with denominators cleared.
P and Q are the average pressures during the two changes. -/
theorem pressure (x y z u v w P Q : ℝ) (hx : 0 < x) (hxy : x < y) (hyz : y < z)
    (first : x*v-y*u = P*(y-x)) (second : y*w-z*v = Q*(z-y))
    (order : P ≤ Q) : (v-u)*(z-y) ≤ (w-v)*(y-x) := by
  have h : 0 ≤ (Q-P)*(y-x)*(z-y) :=
    mul_nonneg (mul_nonneg (sub_nonneg.mpr order) (sub_nonneg.mpr hxy.le))
      (sub_nonneg.mpr hyz.le)
  apply le_of_mul_le_mul_left _ (show 0 < y by linarith)
  linarith only [h, congrArg (fun t => t*(z-y)) first, congrArg (fun t => t*(y-x)) second]

/-- With positive arithmetic mean weight the difference of squares
reduces to a difference of rates. -/
theorem cancel (a b c : ℝ) (ha : 0 < a) (hb : 0 < b)
    (rule : b^2-a^2 = (a+b)/2*c) : b-a = c/2 := by
  apply mul_left_cancel₀ (show a+b ≠ 0 by linarith)
  linarith

/-- The same conclusion holds when the effective strength per rate
increases from one interval to the next. -/
theorem transfer (x y z u v w a b c L M : ℝ)
    (hyz : y < z) (huv : u ≤ v)
    (shape : (v-u)*(z-y) ≤ (w-v)*(y-x))
    (left : b-a = L*(v-u)) (right : c-b = M*(w-v))
    (hL : 0 ≤ L) (hM : L ≤ M) :
    (b-a)*(z-y) ≤ (c-b)*(y-x) := by
  rw [left, right, mul_assoc, mul_assoc M]
  exact (mul_le_mul_of_nonneg_right hM
    (mul_nonneg (sub_nonneg.mpr huv) (sub_nonneg.mpr hyz.le))).trans
      (mul_le_mul_of_nonneg_left shape (le_trans hL hM))

/-- For a difference δ between two rates, the curvature terms
split into a term linear in δ and a known comparison term.
After clearing denominators r is the comparison rate, f = r+δ. -/
theorem curvature (f r k K d : ℝ) (diff : f-r = d) :
    r*k - f*K + k*d = (k-K)*f := by
  linear_combination -k*diff

/-- Once the weighted difference goes from negative to nonnegative,
an ordered forcing term prevents it from going back. The weights
stand for positive integrating factors. -/
theorem noReturn (a b c L M x y : ℝ)
    (left : a < 0) (middle : 0 ≤ b)
    (hx : 0 < x) (hy : 0 < y)
    (first : b-a = x*L) (second : c-b = y*M) (order : L ≤ M) :
    0 < c := by
  have h : 0 < L := pos_of_mul_pos_right (by rw [← first]; linarith : 0 < x*L) hx.le
  linarith [mul_pos hy (h.trans_le order)]

/-- Convert a step from the drawing to material readings. The same
mean d used by the clock gives the multiplier p*q/d on the motion.
Either endpoint can be used for the origin of the velocity term. -/
theorem oneEdge (p q u v d : ℝ) (hp : 0<p) (hq : 0<q) (hd : 0<d) :
    (q*v-p*u)/d = (p*q/d*(v-u)+(q-p)/d*(p*u))/p ∧
    (q*v-p*u)/d = (p*q/d*(v-u)+(q-p)/d*(q*v))/q := by
  constructor <;> field_simp <;> ring

/-- From left and right link momenta and the change of scale to the
acceleration read on the middle mark. R is the material radius.
The coefficient k multiplies the two bare phase increments. -/
theorem threeMarks (p R m k X L U a b : ℝ) (hp : 0<p) (hR : 0<R)
    (force : U-L = -k*m*p^2*(X/p)/(R/p)^3) :
    ((U+b*X)/p-(L+a*X)/p)/p =
      -k*p^2*m*X/R^3+(b-a)/p^2*X := by
  rw [show U = L + (-k*m*p^2*(X/p)/(R/p)^3) by linarith [force]]
  field_simp
  ring

/-- Held paths of given material duration and separation. -/
theorem pairPhase (f A B k T R : ℝ) (hf : 0<f) (hR : 0<R) :
    k*(f*A)*(f*B)*(T/f)/(R/f) = (k*f^2)*A*B*T/R := by
  field_simp

/-- The sign of the change of the two adjacent fractional increments.
The new and old ratios are compared by cross multiplication. -/
theorem twoRatios (p q r : ℝ) (hp : 0<p) (hq : 0<q) (hr : 0<r) :
    (2*(r-q)/(q+r)-2*(q-p)/(p+q))*(q+r)*(p+q) = 4*(p*r-q^2) := by
  have h := add_pos hp hq
  have g := add_pos hq hr
  field_simp
  ring

end ExpansionRate
