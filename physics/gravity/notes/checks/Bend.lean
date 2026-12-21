import Mathlib.Algebra.BigOperators.Group.Finset.Basic
import Mathlib.Algebra.Order.BigOperators.GroupWithZero.Finset
import Mathlib.Basic.Real.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring
import Mathlib.Tactic.Positivity

/-! Projection bounds for the screening test. The signs of the contributions,
the count bounds, and the interpretation of the observations are hypotheses. -/
set_option autoImplicit false
open Finset
namespace Bend

lemma stepSum (f : ℕ → ℝ) (s n : ℕ) :
    ∑ k ∈ range n, (f (s+k+1)-f (s+k)) = f (s+n) - f s := by
  induction n with
  | zero => simp
  | succ n ih =>
    rw [sum_range_succ, ih, ← Nat.add_assoc]
    ring

/-- A first difference can increase by at most n*b in n ticks. -/
lemma drift (f : ℕ → ℝ) (b : ℝ) (s n : ℕ)
    (h : ∀ i, s ≤ i → i < s+n → f (i+2)-2*f (i+1)+f i ≤ b) :
    (f (s+n+1)-f (s+n))-(f (s+1)-f s) ≤ n*b := by
  induction n with
  | zero => simp
  | succ n ih =>
    have hu := ih (fun i lo hi => h i lo (by omega))
    have hv := h (s+n) (by omega) (by omega)
    rw [Nat.cast_succ, ← Nat.add_assoc]
    linarith

/-- Apply the one-tick bound to three equally spaced observations. -/
theorem bend (f : ℕ → ℝ) (b : ℝ) (n : ℕ)
    (h : ∀ i, i < 2*n → f (i+2)-2*f (i+1)+f i ≤ b) :
    f (2*n)-2*f n+f 0 ≤ (n:ℝ)^2*b := by
  have hb : (∑ i ∈ range n,
      ((f (n+i+1)-f (n+i))-(f (0+i+1)-f (0+i)))) ≤
      ∑ _i ∈ range n, n*b := by
    apply sum_le_sum
    intro i hi
    have hi' := mem_range.mp hi
    rw [Nat.add_comm n i, Nat.zero_add]
    exact drift f b i n (fun j _ hj => h j (by omega))
  rw [sum_sub_distrib, stepSum, stepSum, Nat.zero_add, ← two_mul, sum_const,
      card_range, nsmul_eq_mul] at hb
  linarith

/-- Count each group of equal distances once. The j preceding groups
each supply at least one additional strict preference. -/
theorem groups (g : ℕ → ℝ) (a : ℝ) (n : ℕ) (ha : 0 ≤ a)
    (h : ∀ i<n, g i ≤ a*(1/2:ℝ)^i) :
    ∑ i ∈ range n, g i ≤ 2*a := by
  have aux : ∀ m ≤ n, ∑ i ∈ range m, g i ≤ 2*a*(1-(1/2:ℝ)^m) := by
    intro m
    induction m with
    | zero => simp
    | succ m ih =>
      intro hm
      rw [sum_range_succ, pow_succ]
      linarith [ih (by omega), h m hm]
  have hp : 0 ≤ a*(1/2:ℝ)^n := by positivity
  linarith [aux n le_rfl]

/-- Absolute error in one projected observation. u is the computed
projection of the unit direction. r is the reference distance. -/
lemma projected (r t u v d a : ℝ) (ht : 0≤t)
    (hd : |t-r| ≤ d) (ha : |v-u| ≤ a) :
    |t*v-r*u| ≤ (r+d)*a+d*|u| := by
  rw [show t*v-r*u=t*(v-u)+(t-r)*u by ring]
  apply (abs_add_le _ _).trans
  rw [abs_mul, abs_of_nonneg ht, abs_mul]
  exact add_le_add (mul_le_mul (by linarith [(abs_le.mp hd).2] : t ≤ r+d) ha
    (abs_nonneg _) (by linarith [(abs_le.mp hd).2]))
    (mul_le_mul_of_nonneg_right hd (abs_nonneg _))

/-- Errors can line up across the three readings. No independence is assumed. -/
theorem interval (x y z a b c l m u : ℝ)
    (hx : |a-x| ≤ l) (hy : |b-y| ≤ m) (hz : |c-z| ≤ u) :
    (x-2*y+z) - (l+2*m+u) ≤ a-2*b+c := by
  linarith [(abs_le.mp hx).1, (abs_le.mp hy).2, (abs_le.mp hz).1]

end Bend
