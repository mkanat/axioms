import Mathlib.Basic.Real.Basic
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.LinearCombination
import Mathlib.Tactic.Ring
import Mathlib.Tactic.Positivity

/-! Pair balance to first order. Scalar entries in vector formulas
are arbitrary components. The motion and the derivative rules used
in Double the track are hypotheses, not consequences of these identities. -/
noncomputable section
set_option autoImplicit false
namespace Balance

/-- The momentum change read from the receiver acceleration. Clear the
common positive factor. a and b are projections of X on v and w. -/
lemma fromReceiver (s c q a b x v w : ℝ) (hs : 0 < s) :
    let g := 2*q^2-s*c
    let j := g*b+4*q*(c*a-q*b)
    (-c*g*x+(v-w)*j) + v/s*(-c*g*a+(q-s)*j) =
      -g*(c*x+w*b)+(g*v/s+2*c*v-4*q*w)*(c*a-q*b) := by
  dsimp
  field_simp
  ring

lemma denominator (h k p : ℝ) (hh : 0 < h) (hk : 0 < k) (hp : p < 1) :
    0 < 1-p+h*k := by
  have := mul_pos hh hk
  linarith

/-- h and k are the two transverse factors and p is the cross term.
Expanding u dot B uses these three scalar products. -/
lemma transverse (h k p r : ℝ) (hh : 0 < h) (hk : 0 < k)
    (hp : p < 1) (hr : 0 < r) :
    -((1-h^2-p)/(r*h)+(p-1+k^2)/(r*k))/(1-p+h*k)
      = 1/(r*k)-1/(r*h) := by
  have hd := denominator h k p hh hk hp
  field_simp
  ring

/-- Derivative of the common denominator along one axis.
a and b are the radial projections and i,j their derivatives. -/
lemma parallel (a b h k i j : ℝ) (hh : 0 < h) (hk : 0 < k) :
    i*b+a*j+(a*i/h)*k+h*(b*j/k) =
     (a*k+b*h)*(i/h+j/k) := by
  field_simp
  ring

/-- Differentiating B then gives a symmetric matrix if the derivative
of the numerator is symmetric. -/
lemma symmetric (d t i j ij ji : ℝ) (h : ij = ji) :
    -ij/d+i*(t*j)/d^2 = -ji/d+j*(t*i)/d^2 := by
  rw [h]
  ring

/-- Each coefficient H_i gives one force. The change in G is the
difference of those forces, hence the two corrected forces are opposite. -/
lemma forces (p q a b x y g : ℝ) (ha : p=x-a) (hb : q= -y-b)
    (hg : g=x-y) :
    p+(a-g/2)=(x+y)/2 ∧ q+(b-g/2)= -(x+y)/2 := by
  rw [ha, hb, hg]
  constructor <;> ring

/-- Once the weighted gradients are combined, no arm derivative
remains in the angular balance. All cross products are components. -/
lemma rotation (x a b u v : ℝ) (hr : x+a+b=0) :
    x+(a+u)+(b+v)-u-v=0 := by linarith

/-- Boost identity in one direction. The projected rate gradients
are va, wa, vb, wb. ma, mb stand for the two projected velocity
derivatives. ua and ub contain the derivatives of the two arms. -/
lemma boost (x y v w a b va wa vb wb ma mb ua ub : ℝ)
    (h : ma+mb=(-(v*a+w*b)+(x-y)*(wa+vb))/2) :
    -(ma+ua)-(mb+ub)+ua+ub-(v*a+w*b)/2+
       x*((va+vb)/2-(va-wa)/2)+y*(-(wa+wb)/2-(vb-wb)/2)=0 := by
  linear_combination -h

/-- Arbitrary signed lists. The exact rounded transfer is used twice. -/
lemma momentum (t u y z a b : ℚ) :
    ((u-t)+(a-y))+((t-u)+(b-z))+(y+z)=a+b := by ring

/-- There is no accumulation of a separate rounding error at the
intermediate reading. -/
lemma split (t u v a b c : ℚ) :
    ((u-t)+(a-b))+((v-u)+(b-c))=(v-t)+(a-c) := by ring

/-- Work done on the two bodies plus the change in pair energy. -/
lemma energy (v w t d a b : ℝ) (h : (v-w)*t=d) :
    v*(t-a)+w*(-t-b)+(v*a+w*b-d)=0 := by
  rw [← h]
  ring

/-- Check the numbers in the sideways example. -/
lemma sideways :
    let c : ℚ := 1-(3/5)^2
    let g : ℚ := (2-c)/(4/5)
    (-g/(4/5) = -17/8 ∧ g = 17/10 ∧ -g/(4/5)+g+17/40 = 0) := by
  norm_num

end Balance
