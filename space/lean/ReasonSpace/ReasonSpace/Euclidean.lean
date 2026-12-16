import Mathlib.Analysis.InnerProductSpace.Convex
import Mathlib.Analysis.InnerProductSpace.PiL2
import Mathlib.Tactic.Module

noncomputable section
open scoped RealInnerProductSpace
namespace ReasonSpace
variable {V : Type*} [NormedAddCommGroup V] [InnerProductSpace ℝ V]

theorem mid_dist (a b c : V) :
    dist (midpoint ℝ a c) (midpoint ℝ b c) = dist a b / 2 := by
  simp only [dist_eq_norm, midpoint_eq_smul_add, invOf_eq_inv, ← smul_sub,
    add_sub_add_right_eq_sub, norm_smul, Real.norm_eq_abs]
  norm_num
  ring

theorem median (a b x : V) :
    dist (midpoint ℝ a b) x ^ 2 =
    (dist a x ^ 2 + dist b x ^ 2) / 2 - dist a b ^ 2 / 4 := by
  simp only [dist_eq_norm, midpoint_eq_smul_add, invOf_eq_inv, ← real_inner_self_eq_norm_sq,
    inner_sub_left, inner_sub_right, inner_add_left, inner_add_right,
    real_inner_smul_left, real_inner_smul_right]
  rw [real_inner_comm b a, real_inner_comm x a, real_inner_comm x b]
  ring

omit [InnerProductSpace ℝ V] in
theorem dist_sq_le {a b c d : V} :
    dist a b ^ 2 ≤ dist c d ^ 2 ↔ dist a b ≤ dist c d :=
  pow_le_pow_iff_left₀ dist_nonneg dist_nonneg (by decide)

omit [InnerProductSpace ℝ V] in
theorem dist_sq_lt {a b c d : V} :
    dist a b ^ 2 < dist c d ^ 2 ↔ dist a b < dist c d :=
  lt_iff_lt_of_le_iff_le dist_sq_le

omit [InnerProductSpace ℝ V] in
theorem dist_sq_eq {a b c d : V} :
    dist a b ^ 2 = dist c d ^ 2 ↔ dist a b = dist c d :=
  le_antisymm_iff.trans ((and_congr dist_sq_le dist_sq_le).trans le_antisymm_iff.symm)

theorem mid_agree {p q x y : V} (a : dist p x ≤ dist p y) (b : dist q x ≤ dist q y) :
    dist (midpoint ℝ p q) x ≤ dist (midpoint ℝ p q) y ∧
    (dist p x < dist p y ∨ dist q x < dist q y →
      dist (midpoint ℝ p q) x < dist (midpoint ℝ p q) y) := by
  simp only [← dist_sq_le, ← dist_sq_lt, median] at *
  constructor
  · linarith
  · rintro (h | h) <;> linarith

theorem toward (p y : V) (k : ℕ) :
    dist ((fun z => midpoint ℝ z y)^[k] p) y = (1/2:ℝ)^k * dist p y := by
  induction k with
  | zero => simp
  | succ k ih =>
    rw [Function.iterate_succ_apply', pow_succ]
    have h (u : V) : dist (midpoint ℝ u y) y = dist u y / 2 := by
      simpa using mid_dist u y y
    rw [h, ih]
    ring

theorem eventual {p x y : V} (h : dist p x < dist p y) :
    ∃ k : ℕ, 0 < k ∧ dist p x < dist p ((fun z => midpoint ℝ z y)^[k] p) := by
  have py := lt_of_le_of_lt dist_nonneg h
  obtain ⟨k, hk⟩ := exists_pow_lt_of_lt_one (div_pos (sub_pos.mpr h) py)
    (by norm_num : (1/2:ℝ) < 1)
  rw [lt_div_iff₀ py, ← toward] at hk
  refine ⟨k, ?_, ?_⟩
  · by_contra! hk'
    rw [Nat.eq_zero_of_le_zero hk', Function.iterate_zero_apply] at hk
    linarith [dist_nonneg (x := p) (y := x)]
  · linarith [dist_triangle p ((fun z => midpoint ℝ z y)^[k] p) y]

end ReasonSpace
