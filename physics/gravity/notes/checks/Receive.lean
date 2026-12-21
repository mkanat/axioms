import Mathlib.Analysis.Real.Sqrt
import Mathlib.Algebra.Order.BigOperators.Group.Finset
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.LinearCombination
import Mathlib.Tactic.Ring
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Positivity

/-! The receiver on a weak trial path. Scalar formulas for vectors below
are for an arbitrary component. The field, free-motion law, transverse
arrival and interval enclosures are hypotheses. -/
noncomputable section
set_option autoImplicit false
open Finset
namespace Receive

/-- Combine the two coefficients of the series for F and F'.
The derivative sum has been multiplied by z. -/
lemma terms (z : ℝ) (n : ℕ) :
    (1-z) * ((∑ k ∈ range n, z^k / (2*(k:ℝ)+1)) +
      2 * ∑ k ∈ range n, (k:ℝ)*z^k / (2*k+1)) = 1-z^n := by
  induction n with
  | zero => simp
  | succ n ih =>
    rw [sum_range_succ, sum_range_succ, pow_succ]
    have a : z^n/(2*(n:ℝ)+1)+2*((n:ℝ)*z^n/(2*n+1))=z^n := by
      field_simp
      ring
    linear_combination ih + (1-z) * a

/-- Combine the derivatives of 2*l*F(z)/S at fixed l.
The result is the common radial factor. -/
lemma radial (S l z F F' : ℝ) (h : (1-z)*(F+2*z*F')=1)
    (hs : 0<S) (hz : z<1) :
    2*l/S^2 * (F+2*z*F') = 2*l/(S^2*(1-z)) := by
  rw [show F+2*z*F'=1/(1-z) from (eq_div_iff (by linarith)).2 (by linarith)]
  have hu : 0<1-z := by linarith
  field_simp

lemma joinWeights (a b U E y₀ y₁ S l F' : ℝ) (he : y₁-y₀=l) :
    -(1-y₀)*E*(a+4*l/S^3*F'*(l*U)) -
      (1-y₁)*E*(b-4*l/S^3*F'*(l*U)) =
    (1-y₀)*(-E*a)+(1-y₁)*(-E*b)-E*(4*(l/S)^3*F')*U := by
  rw [← he]
  ring

/-- R is the propagation time at the crossing, W is the receiver
velocity component, N the radial one. Lambda=R*(1-N dot W). -/
lemma front (R W N NW d j X U V y : ℝ) (hr : 0<R)
    (hR : R=d-j+y) (hN : R*N=X+(d-j)*V+y*W) (hu : U=W-V) :
    (W-N)/(1-NW) = ((d-j)*U-X)/(R*(1-NW)) := by
  have h : (d-j)*U-X=R*(W-N) := by
    rw [hu]
    linear_combination hN - W * hR
  rw [h, mul_div_mul_left _ _ hr.ne']

lemma light (a b I : ℝ) :
    (b-a)+2*a-2*b=a-b ∧ (I-a)+2*a-2*I=a-I := by
  constructor <;> ring

/-- Changes of the time and space entries at the balanced right-angle turn. -/
lemma turn (r : ℝ) :
    (5/4:ℝ)*(3/5)^2+(39/20:ℝ)*(5/13)^2 = 48/65 ∧
    5/4*(1-3/5)+39/20*(1+5/13) = (5/4:ℝ)+39/20 ∧
    2/r*((5/4+39/20)-(5/4*(1-3/5)^2+39/20*(1+5/13)^2)) = -96/(65*r) := by
  refine ⟨by norm_num, by norm_num, ?_⟩
  ring

/-- Error in the vector made with the two interval midpoints. -/
lemma accuracy (d x u a b e f : ℝ) (hx : |x|≤2*(d+1)) (hu : |u|≤2)
    (ha : |a|≤e/2) (hb : |b|≤f/2)
    (hw : (d+1)*e+f ≤ 1/(d+1)^3) :
    |a*x+b*u| ≤ 1/(d+1)^3 := by
  have he := (abs_nonneg a).trans ha
  have hf := (abs_nonneg b).trans hb
  apply (abs_add_le _ _).trans
  rw [abs_mul, abs_mul]
  have h := add_le_add (mul_le_mul ha hx (abs_nonneg _) he)
    (mul_le_mul hb hu (abs_nonneg _) hf)
  linarith

/-- Four new arrival dates cannot fit. There may be one step already active. -/
lemma atMostThree (a b c d : ℝ) (ha : 0<a) (hb : a+2/3≤b)
    (hc : b+2/3≤c) (hd : c+2/3≤d) : 2<d := by linarith

lemma fourPieces (r d : ℝ) (hr : 0<r) (hd : 1≤d) (h : r≤4*d/3+2) :
    4/(d+1)^3 ≤ 32/r^3 := by
  have hh := pow_le_pow_left₀ hr.le (show r≤2*(d+1) by linarith) 3
  field_simp
  linarith
/-- No integrals are needed for the bound on a ray of any finite length.
Compare 1/S³ with the difference of two consecutive direction cosines. -/
lemma strip (b x y R S : ℝ) (hb : 0<b) (hx : 0≤x) (hy : x<y)
    (hr : 0<R) (hs : 0<S) (hR : R^2=b^2+x^2) (hS : S^2=b^2+y^2) :
    (y-x)*b^2/S^3 ≤ y/S-x/R := by
  have step : 0 < y-x := by linarith
  have ys : 0 ≤ y := by linarith
  have rs : R≤S := by nlinarith
  have hprod : (R*S)^2=(b^2+x*y)^2+b^2*(y-x)^2 := by
    rw [mul_pow,hR,hS]
    ring
  have hp : b^2+x*y≤R*S := by
    nlinarith [mul_nonneg (sq_nonneg b) (sq_nonneg (y-x)),mul_pos hr hs]
  have hid : (y*R-x*S)*(R+S)=(y-x)*(R*S+b^2-x*y) := by
    linear_combination y * hR - x * hS
  have hden : R*(R+S) ≤ 2*S^2 := by nlinarith
  have hh : (y-x)*b^2 * (R*(R+S)) ≤ (y*R-x*S)*(R+S)*S^2 := by
    rw [hid]
    calc
      _ ≤ (y-x)*b^2 * (2*S^2) := mul_le_mul_of_nonneg_left hden (by positivity)
      _ = (y-x)*(2*b^2)*S^2 := by ring
      _ ≤ _ := mul_le_mul_of_nonneg_right
        (mul_le_mul_of_nonneg_left (by linarith) step.le) (sq_nonneg _)
  field_simp
  apply le_of_mul_le_mul_right _ (by positivity : 0<R+S)
  linarith

lemma sideSum (b x v : ℝ) (r : ℕ → ℝ) (n : ℕ)
    (hb : 0<b) (hx : 0≤x) (hv : 0<v)
    (hr : ∀ j, 0<r j) (hs : ∀ j, (r j)^2=b^2+(x+j*v)^2) :
    (∑ j ∈ range n, 1/(r (j+1))^3) * (v*b^2) ≤
      (x+n*v)/r n-x/r 0 := by
  induction n with
  | zero => simp
  | succ n ih =>
    have ha := strip b (x+n*v) (x+((n+1:ℕ):ℝ)*v) (r n) (r (n+1)) hb
      (by positivity) (by rw [Nat.cast_succ]; linarith) (hr n) (hr (n+1)) (hs n) (hs (n+1))
    rw [show x+((n+1:ℕ):ℝ)*v-(x+n*v)=v by rw [Nat.cast_succ]; ring] at ha
    rw [sum_range_succ, add_mul, show 1/(r (n+1))^3 * (v*b^2) =
      v*b^2/(r (n+1))^3 by ring]
    linarith

lemma side (b x v : ℝ) (r : ℕ → ℝ) (n : ℕ)
    (hb : 0<b) (hx : 0≤x) (hv : 0<v)
    (hr : ∀ j, 0<r j) (hs : ∀ j, (r j)^2=b^2+(x+j*v)^2) :
    ∑ j ∈ range (n+1), 1/(r j)^3 ≤ 1/b^3 + 1/(v*b^2) := by
  have h0 : b ≤ r 0 := by nlinarith [hs 0, hr 0, sq_nonneg (x+(0:ℕ)*v)]
  have hn : x+n*v ≤ r n := by nlinarith [hs n, hr n]
  have h := sideSum b x v r n hb hx hv hr hs
  rw [sum_range_succ', add_comm]
  refine add_le_add (one_div_le_one_div_of_le (by positivity)
    (pow_le_pow_left₀ hb.le h0 3)) ?_
  apply (le_div_iff₀ (by positivity)).2
  exact h.trans ((sub_le_self _ (div_nonneg hx (hr 0).le)).trans
    ((div_le_one (hr n)).2 hn))

lemma rayBound (b v M : ℝ) (hb : 0<b) (hv : 2/3≤v) (hm : 0≤M) :
    32*M*(2*(1/b^3 + 1/(v*b^2))) ≤ 4*M/b*(16/b^2 + 24/b) := by
  have vp : 0<v := by linarith
  field_simp
  nlinarith [mul_nonneg (mul_nonneg hm hb.le) (show 0≤3*v-2 by linarith)]
/-- Exact first-order longitudinal motion. v is the velocity correction
and x the displacement correction. f is the per-step delay. -/
lemma lightFlight (a f v x : ℕ → ℝ)
    (h₁ : v 0 = -a 0) (h₂ : x 0 = 0)
    (h₃ : ∀ j, v (j+1) = v j + (a j - a (j+1)))
    (h₄ : ∀ j, x (j+1) = x j + v j + (a j - f j)) (n : ℕ) :
    v n = -a n ∧ x n = -∑ j ∈ range n, f j := by
  induction n with
  | zero => simp [h₁, h₂]
  | succ n ih =>
    rw [h₃, h₄, ih.1, ih.2, sum_range_succ]
    constructor <;> ring

/-- Error after carrying the previous velocity through each new displacement.
v, x and t are signed errors in projected velocity, position and delay. -/
lemma carry (v x t e : ℕ → ℝ) (b : ℝ)
    (hv : |v 0| ≤ b) (hx : x 0 = 0) (ht : t 0 = 0)
    (hk : ∀ j, |v (j+1) - v j| ≤ e j)
    (hl : ∀ j, |x (j+1) - (x j + v j)| ≤ e j)
    (hf : ∀ j, |t (j+1) - t j| ≤ e j) (n : ℕ) :
    |v n| ≤ b + ∑ j ∈ range n, e j ∧
    |x n| ≤ n*(b + ∑ j ∈ range n, e j) ∧
    |t n| ≤ ∑ j ∈ range n, e j := by
  induction n with
  | zero => simp [hv, hx, ht]
  | succ n ih =>
    obtain ⟨a, c, g⟩ := ih
    have plus (p q : ℝ) (h : |p-q| ≤ e n) : |p| ≤ |q|+e n := by
      have hh := abs_add_le q (p-q)
      rw [add_sub_cancel] at hh
      linarith
    have hpos := mul_nonneg (Nat.cast_nonneg (α:=ℝ) n)
      ((abs_nonneg _).trans (hk n))
    rw [sum_range_succ, Nat.cast_succ]
    refine ⟨?_,?_,?_⟩
    · linarith [plus _ _ (hk n)]
    · linarith [plus _ _ (hl n), abs_add_le (x n) (v n)]
    · linarith [plus _ _ (hf n)]

end Receive
