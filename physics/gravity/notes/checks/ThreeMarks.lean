import Mathlib.Algebra.BigOperators.Ring.Finset
import Mathlib.Basic.Real.Basic
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring
import Mathlib.Tactic.Positivity
import Mathlib.Algebra.Order.BigOperators.Group.Finset

/-! Algebra of an isolated change after one, two and three marks.
The hypotheses about spatial moments and repeating a step are explicit. -/
set_option autoImplicit false
noncomputable section
namespace ThreeMarks

theorem joins {R : Type*} [CommRing R] (A u v w : R)
    (h : v = A*u) (g : w + u = A*v) :
    w*u + u*u = v*v := by
  rw [← add_mul, g, mul_assoc, mul_comm v u, ← mul_assoc, ← h]

def fourth (s m a b : ℝ) : ℝ :=
  (a^4+b^4)*m + 6*a^2*b^2*s^2

theorem directional (s m : ℝ)
    (h : 3*fourth s m 3 1 + fourth s m 1 1 = 4*fourth s m 2 2) :
    5*m = 9*s^2 := by
  unfold fourth at h
  linarith

def radial (d s m a b : ℝ) : ℝ :=
  d*(a^4+b^4)*m + 2*(d+2)*a^2*b^2*s^2

theorem dimension (d s m : ℝ)
    (h : 3*radial d s m 3 1 + radial d s m 1 1 = 4*radial d s m 2 2) :
    5*d*(m-s^2) = 2*(3-d)*s^2 := by
  unfold radial at h
  linarith

theorem atThree (s m : ℝ)
    (h : 3*radial 3 s m 3 1 + radial 3 s m 1 1 = 4*radial 3 s m 2 2) :
    m = s^2 := by
  linarith only [dimension 3 s m h]

theorem atMostThree (d s m : ℝ) (hd : 0 < d) (hs : 0 < s)
    (hv : s^2 ≤ m)
    (h : 3*radial d s m 3 1 + radial d s m 1 1 = 4*radial d s m 2 2) :
    d ≤ 3 := by
  have z : 0 ≤ 2*(3-d)*s^2 := by
    rw [← dimension d s m h]
    exact mul_nonneg (by positivity) (sub_nonneg.mpr hv)
  exact le_of_not_gt (fun ht => not_lt_of_ge z
    (mul_neg_of_neg_of_pos (mul_neg_of_pos_of_neg (by norm_num) (sub_neg.mpr ht))
      (by positivity)))

theorem oneRadius {I : Type*} (u : Finset I) (w y : I → ℝ)
    (hw : ∀ i ∈ u, 0 < w i) (total : (∑ i ∈ u, w i) = 1)
    (s : ℝ) (hs : (∑ i ∈ u, w i*y i) = s)
    (hm : (∑ i ∈ u, w i*y i^2) = s^2) (j : I) (hj : j ∈ u) : y j = s := by
  have hz : (∑ i ∈ u, w i*(y i-s)^2) = 0 := by
    calc
      _ = ∑ i ∈ u, (w i*y i^2 - w i*y i*(2*s) + w i*s^2) := by
        apply Finset.sum_congr rfl
        intros
        ring
      _ = 0 := by
        rw [Finset.sum_add_distrib, Finset.sum_sub_distrib, ← Finset.sum_mul,
          ← Finset.sum_mul, total, hs, hm]
        ring
  have h := Finset.single_le_sum (f := fun i => w i*(y i-s)^2)
    (fun i hi => mul_nonneg (hw i hi).le (sq_nonneg _)) hj
  rw [hz] at h
  exact sub_eq_zero.mp (sq_eq_zero_iff.mp
    (le_antisymm (nonpos_of_mul_nonpos_right h (hw j hj)) (sq_nonneg _)))

theorem firstCubic (n : ℕ) :
    2^(n+3+3) < 3^(n+3+1) + (5:ℕ) := by
  have aux : 2^(n+6) < (3:ℕ)^(n+4) := by
    induction n with
    | zero => norm_num
    | succ n ih =>
      rw [Nat.succ_add, Nat.succ_add, pow_succ 2 (n+6), pow_succ 3 (n+4)]
      omega
  exact lt_trans aux (Nat.lt_add_of_pos_right (by decide))

/-- The coefficient at an exposed point of a convolution.
An isolated farthest point can be exposed by looking along its direction. -/
def atom {I : Type*} (s : Finset I) (w x : I → ℝ) (a b z : ℝ) : ℝ :=
  ∑ i ∈ s, ∑ j ∈ s, if a*x i + b*x j = z then w i*w j else 0

theorem exposed {I : Type*} (s : Finset I) (w x : I → ℝ) (k : I) (hk : k ∈ s)
    (h : ∀ i ∈ s, i ≠ k → x i < x k)
    (a b : ℝ) (ha : 0 < a) (hb : 0 < b) :
    atom s w x a b ((a+b)*x k) = w k*w k := by
  classical
  have top (j : I) (hj : j ∈ s) : x j ≤ x k := by
    by_cases h' : j = k
    · rw [h']
    · exact (h j hj h').le
  unfold atom
  rw [Finset.sum_eq_single_of_mem k hk]
  · rw [Finset.sum_eq_single_of_mem k hk]
    · exact ite_eq_left (by ring)
    · intro j hj hn
      exact ite_eq_right (ne_of_lt (by
        rw [add_mul]
        exact add_lt_add_right (mul_lt_mul_of_pos_left (h j hj hn) hb) _))
  · intro i hi hn
    apply Finset.sum_eq_zero
    intro j hj
    exact ite_eq_right (ne_of_lt (by
      rw [add_mul]
      exact add_lt_add_of_lt_of_le (mul_lt_mul_of_pos_left (h i hi hn) ha)
        (mul_le_mul_of_nonneg_left (top j hj) hb.le)))

theorem noFiniteList {I : Type*} (s : Finset I) (w x : I → ℝ) (k : I)
    (hk : k ∈ s) (hn : w k ≠ 0) (hp : 0 < x k)
    (h : ∀ i ∈ s, i ≠ k → x i < x k)
    (join : ∀ z, 3*atom s w x 3 1 z + atom s w x 1 1 z =
                   4*atom s w x 2 2 z) : False := by
  have top (j : I) (hj : j ∈ s) : x j ≤ x k := by
    by_cases e : j = k
    · rw [e]
    · exact (h j hj e).le
  have zero : atom s w x 1 1 (4*x k) = 0 := by
    apply Finset.sum_eq_zero
    intro i hi
    apply Finset.sum_eq_zero
    intro j hj
    exact ite_eq_right (by linarith only [top i hi, top j hj, hp])
  have a := exposed s w x k hk h 3 1 (by norm_num) (by norm_num)
  have b := exposed s w x k hk h 2 2 (by norm_num) (by norm_num)
  norm_num at a b
  have c := join (4*x k)
  rw [a, b, zero] at c
  exact (mul_ne_zero hn hn) (by linarith only [c])

/-- A constant input gives twice the first response at a symmetric
release. This is the analogous test with the input kept on. -/
theorem heldJoins {R : Type*} [CommRing R] (A u v w : R)
    (h : v = A*u + 2*u) (g : w + u = A*v + 2*u) :
    w*u = (v-u)^2 := by
  rw [show w = A*v + u by
    calc
      _ = (w+u)-u := by ring
      _ = _ := by rw [g]; ring]
  rw [h]
  ring

/-- Once F acts on a Fourier mode as twice the cosine, the held
response (after multiplying by the frequency squared) is 1-cos(n z). -/
theorem heldNext (p q r c : ℝ) (h : r+p = 2*c*q) :
    (1-r)+(1-p) = 2*c*(1-q)+2*(1-c) := by linarith

theorem halfSize (c : ℝ) :
    (1-(2*c^2-1))/2 = (1+c)*(1-c) := by ring

/-- Breaking a ruler segment at the initial mark yields the same inward
slope for every pair of radii with the original as geometric mean. -/
theorem reciprocal (u r a b : ℝ)
    (ha : 0 < a) (hb : 0 < b) (hab : a < b) (h : a*b = r^2) :
    (u/a-u/b)/(b-a) = u/r^2 := by
  rw [← h]
  have hf := sub_pos.mpr hab
  field_simp

/-- Density of the sum of two equal half-radius directions, averaged
over a shell of positive thickness, in angularly normalized units. -/
theorem shellRatio (a b : ℝ)
    (ha : 0 ≤ a) (hab : a < b) :
    (b^2-a^2)/((b^3-a^3)/3) = 3*(a+b)/(a^2+a*b+b^2) := by
  have hb : 0 < b := lt_of_le_of_lt ha hab
  have ht : 0 < b^3-a^3 := by
    rw [show b^3-a^3 = (b-a)*(a^2+a*b+b^2) by ring]
    exact mul_pos (sub_pos.mpr hab) (by positivity)
  field_simp
  ring

end ThreeMarks
