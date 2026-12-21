import Mathlib.Basic.Real.Basic
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.LinearCombination
import Mathlib.Tactic.Ring
import Mathlib.Tactic.Positivity

/-! Energy and momentum from two ends of each step. These are algebraic
identities conditional on the proposed motion. Vector formulas with a
single component are valid for each component separately. -/
noncomputable section
set_option autoImplicit false
namespace Ends

/-- With y positive, r and h exceed the absolute projections. -/
lemma denominator (y q a b r h : ℝ) (hy : 0 < y) (hq : 0 < q)
    (hr : |a| < r) (hh : |b| < h) : 0 < q*y+a*b+r*h := by
  have h₁ := mul_le_mul (le_of_lt hr) (le_of_lt hh) (abs_nonneg b)
    (le_trans (abs_nonneg a) (le_of_lt hr))
  rw [← abs_mul] at h₁
  linarith [neg_le_abs (a*b), mul_pos hq hy]

/-- Contract R/C with the first trial. Exchange the two to obtain
the other contraction. -/
lemma contract (y s q a b r h : ℝ) (hh : 0 < h)
    (hd : 0 < q*y+a*b+r*h) (hs : r^2 = s*y+a^2) :
    ((s*y+a^2)/r+(q*y+a*b)/h)/(q*y+a*b+r*h)=1/h := by
  rw [← hs]
  field_simp
  ring

/-- If a residual lies in the span and annihilates the three generators,
it has zero square. The second implication is the timelike test using
the Cauchy inequality for the spatial part. -/
lemma uniqueness (a b c z v w square time speed : ℝ)
    (h : square=a*z+b*v+c*w) (hz : z=0) (hv : v=0) (hw : w=0)
    (hs : speed < 1) (hc : time^2 ≤ speed*(time^2-square)) :
    square=0 ∧ time=0 := by
  rw [hz, hv, hw] at h
  simp at h
  rw [h, sub_zero] at hc
  refine ⟨h, ?_⟩
  by_contra hn
  have hp := mul_lt_mul_of_pos_right hs (sq_pos_of_ne_zero hn)
  linarith

/-- Projections on V, W and X of (c X - b W) / h³.
The first is the derivative of 1/h along V. -/
lemma derivative (y c q a b h : ℝ) (hh : 0 < h) (hs : h^2=c*y+b^2) :
    (c*a-b*q)/h^3= -(q*b-c*a)/h^3 ∧
    (c*b-b*c)/h^3=0 ∧ (-c*y-b^2)/h^3= -1/h := by
  refine ⟨by ring, by ring, ?_⟩
  field_simp
  linear_combination hs

/-- At a future front, T is positive and both projections are positive.
Taking the zero-y limit gives the whole front coefficient. -/
lemma front (a b x : ℝ) (ha : 0 < a) (hb : 0 < b) :
    (a*x/a+b*x/b)/(a*b+a*b) = x/(a*b) := by
  field_simp

/-- The combination used to convert canonical momentum to velocity.
s=1-|v|², q=1-v dot w. -/
lemma drift (s c q v w : ℝ) (hs : 0 < s) :
    let g := 2*q^2-s*c
    let d := g/s+2*c
    g*v+d*v-4*q*w-v*(d*(1-s)-4*q*(1-q))=4*q*(v-w) := by
  dsimp
  field_simp
  ring

/-- A velocity derivative of the scalar phase is projected by
I-v vᵀ. The two identities apply to lambda and the angle. -/
lemma projections (s q v w x t a : ℝ) (hs : 0 < s) (ha : a=t-x) :
    q/s*v-w-v*(q/s*(1-s)-(1-q))=v-w ∧
    -x+a*v/s-v*(-x+a*(1-s)/s) = -x+t*v := by
  rw [ha]
  constructor <;> field_simp <;> ring

/-- The derivative of the phase with respect to the sum of the two
angles. g is the common prefactor. -/
lemma phase (e z g f df : ℝ) (he : 0 < e+1) (hz : z^2 < 1)
    (hf : f+2*((e-1)/(e+1)*z^2)*df=1/(1-(e-1)/(e+1)*z^2)) :
    g/(e+1)*(1-z^2)*(f+2*((e-1)/(e+1)*z^2)*df)=
      g/(e+(1+z^2)/(1-z^2)) := by
  rw [hf]
  have h : 0 < 1-z^2 := by linarith
  rw [show 1-(e-1)/(e+1)*z^2=(e+(1+z^2)/(1-z^2))*(1-z^2)/(e+1) by
    field_simp
    ring]
  have hp : 0 < e+(1+z^2)/(1-z^2) := by
    have h₁ : (1:ℝ) ≤ (1+z^2)/(1-z^2) := by
      rw [le_div_iff₀ h]
      nlinarith [sq_nonneg z]
    linarith
  field_simp

/-- In the light limit the uncertain sign only multiplies a difference
of the two factors. At zero projection this difference is zero. -/
lemma light (m q h k b a f g i j : ℝ) (hq : 0 < q) :
    m/q*(i-h*f-a*b*f) - m/q*(j-k*g-a*(b+q)*g)-m*a*f =
    m/q*(i-j+k*g-h*f+a*(b+q)*(g-f)) := by
  field_simp
  ring

/-- Splitting either straight piece leaves the same rectangular sum. -/
lemma split (a b c d e f : ℝ) :
    (d-b-c+a)+(f-d-e+c)=f-b-e+a := by ring

/-- Symmetric arrays at two turns, with the time and longitudinal
rows equal as a consequence of the four balance conditions. -/
lemma transverse (x y z t u v a b c d e f : ℝ) :
    2*((t*d-2*(u*e+v*f+t*d)+
        (x*a+y*b+2*z*c+2*u*e+2*v*f+t*d))-
        (t-x-y-t)*(d-a-b-d)/2) =
      (x-y)*(a-b)+4*z*c := by ring

end Ends
