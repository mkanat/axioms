import Mathlib.NumberTheory.Real.Irrational
import Mathlib.Analysis.Real.Sqrt
import Mathlib.Topology.Order.Basic
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.LinearCombination
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring

/-! Conditional algebra for a radial move with rational squared distances.
The interval choices, smooth calculus and interpretation of the tests
are given in the accompanying research notes. -/
noncomputable section
set_option autoImplicit false
namespace Stretch

open Filter Topology

/-- Step as a fraction of the line follows by polarization. -/
theorem fraction (x s t f : ℝ) (hx : 0 < x) (hs : s=f^2*x)
    (ht : t=(1-f)^2*x) : f=(x+s-t)/(2*x) := by
  rw [eq_div_iff (by positivity),hs,ht]
  ring

/-- A radial fraction f(r) must scale by an eighth if the step drops
to a quarter when distance doubles. -/
theorem doubling (f : ℝ → ℝ) (r : ℝ)
    (h : ∀ x : ℝ, r ≤ x → f (2*x)=f x/8) (hr : 0 < r) (n : ℕ) :
    (2^n*r)^3*f (2^n*r) = r^3*f r := by
  induction n with
  | zero => simp
  | succ n ih =>
    have hn : (1:ℝ) ≤ 2^n := one_le_pow₀ (by norm_num)
    have hr' : r ≤ 2^n*r := by nlinarith
    rw [pow_succ' (2 : ℝ) n,mul_assoc (2:ℝ) (2^n) r,h _ hr']
    linear_combination ih

theorem sameLimit (f : ℝ → ℝ) (M r : ℝ) (hr : 0 < r)
    (h : ∀ x : ℝ, r ≤ x → f (2*x)=f x/8)
    (lim : Tendsto (fun n : ℕ => (2^n*r)^3*f (2^n*r)) atTop (𝓝 M)) :
    r^3*f r = M := by
  simp_rw [doubling f r h hr] at lim
  exact tendsto_nhds_unique tendsto_const_nhds lim

theorem twoLines (a b : ℚ) (hb : b ≠ 0) (t : ℝ) (ht : t ≠ 0) :
    t^3*(a:ℝ) ≠ (t*√2)^3*(b:ℝ) := by
  intro h
  apply irrational_sqrt_two.ne_rat (a/(2*b))
  push_cast
  rw [eq_div_iff (by exact mul_ne_zero (by norm_num) (by exact_mod_cast hb))]
  have h2 : (√2:ℝ)^2=2 := Real.sq_sqrt (by norm_num)
  have h3 : (√2:ℝ)^3 = 2*√2 := by rw [pow_succ,h2]
  rw [mul_pow,h3] at h
  apply sub_eq_zero.mp
  apply (mul_eq_zero.mp (show (√2*(2*(b:ℝ))-(a:ℝ))*t^3=0 by
    linear_combination -h)).resolve_right (pow_ne_zero _ ht)

/-- A=s+ab, B=a+b for neighboring radii a,b. -/
def num (A B s : ℝ) := B*(3*A^2+B^2*s)
def den (A B s : ℝ) := A*(A^2+3*B^2*s)

theorem products (a b r : ℝ) :
    let A := r^2+a*b
    let B := a+b
    den A B (r^2)-r*num A B (r^2) = ((r-a)*(r-b))^3 ∧
    den A B (r^2)+r*num A B (r^2) = ((r+a)*(r+b))^3 := by
  dsimp [den,num]
  constructor <;> ring

theorem reduced (u r p q k : ℝ) (hq : q ≠ 0)
    (hm : q-r*p = -(u^3)*k) (hp : q+r*p=k) :
    r*(p/q)=(1+u^3)/(1-u^3) := by
  have he : (1-u^3)*k=2*q := by linear_combination -hm-hp
  have hu : 1-u^3 ≠ 0 := by
    intro h
    rw [h,zero_mul] at he
    exact hq (by linarith)
  rw [← mul_div_assoc,div_eq_div_iff hq hu]
  linear_combination -hm-u^3*hp

theorem logProduct (a b : ℝ) :
    (1-a^2)/2*b-a*((1-b^2)/2) = (b-a)*(1+a*b)/2 := by ring

theorem logSecond (a b : ℝ) :
    ((-(1-b^2)/2-(1-a^2)/2)*(1+a*b)+(b-a)^2*(1+a*b)/2)/2
      = -(1+a*b)*(1-a^2-b^2+a*b)/2 := by ring

theorem pullOrder (eta D : ℝ) (h : |eta-1| ≤ 1/100) (g : |D| ≤ 13/100) :
    0 < eta ∧ 0 < D+2*eta := by
  rw [abs_le] at h g
  constructor <;> linarith

end Stretch
