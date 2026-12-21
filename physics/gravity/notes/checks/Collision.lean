import Mathlib.Basic.Real.Basic
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.LinearCombination
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

/-! Algebra for scattering with unassigned source strengths. These are
conditional identities. The vacuum hypothesis and the angular response
of a coasting body enter separately in the accompanying research notes. -/
set_option autoImplicit false
noncomputable section
namespace Collision

def trace (l s x : ℝ) : ℝ :=
  ((1+l)*(s-x^2)+2*l*(1-s))/(1-x)

theorem splitTrace (l s x : ℝ) (hx : 1-x ≠ 0) :
    trace l s x = (1+l)*(1+x)+(l-1)*(1-s)/(1-x) := by
  unfold trace
  field_simp
  ring

theorem whole (s x : ℝ) (hx : 1-x ≠ 0) :
    trace 1 s x = 2*(1+x) := by
  rw [splitTrace _ _ _ hx]
  ring

def cubic (a b c d t : ℝ) : ℝ := a+b*t+c*t^2+d*t^3

theorem fourSamples (a b c d : ℝ)
    (hm : cubic a b c d (-1) = 0) (hz : cubic a b c d 0 = 0)
    (hp : cubic a b c d 1 = 0) (ht : cubic a b c d 2 = 0) :
    a = 0 ∧ b = 0 ∧ c = 0 ∧ d = 0 := by
  unfold cubic at *
  refine ⟨?_, ?_, ?_, ?_⟩ <;> linarith

def mismatch (a b A B C D t : ℝ) : ℝ :=
  A+B*t+C/(1-a*t)+D/(1-b*t)

theorem clear (a b A B C D t : ℝ) (ha : 1-a*t ≠ 0) (hb : 1-b*t ≠ 0)
    (h : mismatch a b A B C D t = 0) :
    cubic (A+C+D) (B-(a+b)*A-b*C-a*D) (a*b*A-(a+b)*B) (a*b*B) t = 0 := by
  unfold mismatch at h
  have ca := div_mul_cancel₀ C ha
  have db := div_mul_cancel₀ D hb
  unfold cubic
  linear_combination (1-a*t)*(1-b*t)*h - (1-b*t)*ca - (1-a*t)*db

theorem fourViews (a b A B C D : ℝ) (ha : a ≠ 0) (hb : b ≠ 0) (hab : a-b ≠ 0)
    (obs : ∀ t : ℝ, (t = -1 ∨ t = 0 ∨ t = 1 ∨ t = 2) →
      1-a*t ≠ 0 ∧ 1-b*t ≠ 0 ∧ mismatch a b A B C D t = 0) :
    C = 0 ∧ D = 0 := by
  have f : ∀ t : ℝ, (t = -1 ∨ t = 0 ∨ t = 1 ∨ t = 2) →
      cubic (A+C+D) (B-(a+b)*A-b*C-a*D) (a*b*A-(a+b)*B) (a*b*B) t = 0 := by
    intro t ht
    obtain ⟨u,v,w⟩ := obs t ht
    exact clear _ _ _ _ _ _ _ u v w
  obtain ⟨e0,e1,e2,e3⟩ := fourSamples _ _ _ _
    (f (-1) (by simp)) (f 0 (by simp)) (f 1 (by simp)) (f 2 (by simp))
  have hB : B = 0 := (mul_eq_zero.mp e3).resolve_left (mul_ne_zero ha hb)
  have hA : A = 0 := by
    rw [hB,mul_zero,sub_zero] at e2
    exact (mul_eq_zero.mp e2).resolve_left (mul_ne_zero ha hb)
  have hC : C = 0 := by
    apply (mul_eq_zero.mp (show (a-b)*C = 0 by
      linear_combination e1 + a*e0 + b*hA - hB)).resolve_left hab
  exact ⟨hC, by linarith⟩

theorem weight (e l s : ℝ) (he : e ≠ 0) (hs : 1-s ≠ 0)
    (h : e*(l-1)*(1-s) = 0) : l = 1 := by
  have h1 := (mul_eq_zero.mp h).resolve_right hs
  exact sub_eq_zero.mp ((mul_eq_zero.mp h1).resolve_left he)

theorem balance (e p : ℝ) (hp : 2*(e+p)=0) (hm : 2*(e-p)=0) :
    e = 0 ∧ p = 0 := by constructor <;> linarith

theorem sameRatio (M N m n x y : ℝ) (hm : m ≠ 0) (hn : n ≠ 0) (hx : x ≠ 0)
    (hs : M*x+N*y=0) (hi : m*x+n*y=0) : M/m = N/n := by
  rw [div_eq_div_iff hm hn]
  apply sub_eq_zero.mp
  apply (mul_eq_zero.mp (show (M*n-N*m)*x=0 by
    linear_combination n*hs - N*hi)).resolve_right hx

end Collision
