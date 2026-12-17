import Knowing.Tilt
import Mathlib.Analysis.SpecialFunctions.Log.Basic

/-! # A capped charge on the one marked location in each independent row -/

noncomputable section
namespace Knowing.SparseQueries
open Finset
open scoped Classical

open Real

variable {R C : Type} [Fintype R] [DecidableEq R] [Fintype C] [DecidableEq C]
    {a ρ : ℝ}

/-- Values of y are in units of the cap. A pool records the possible
positions of the mark left by the classical transcript. A blank row
can be represented by a singleton dummy position never charged. -/
def potential (a : ℝ) (P : R → Finset C) (y : R → C → ℝ) :=
  ∏ i, ∑ j ∈ P i, (1 + a*y i j)

def factor (a : ℝ) (P : R → Finset C) (y : R → C → ℝ) (i : R) (j : C) :=
  if j ∈ P i then 1 + a*y i j else 0

omit [DecidableEq R] [DecidableEq C] [Fintype C] in
theorem potential.nonneg (ha : 0 ≤ a) (P : R → Finset C) {y : R → C → ℝ}
    (pos : ∀ i j, 0 ≤ y i j) : 0 ≤ potential a P y :=
  prod_nonneg fun i _ => sum_nonneg fun j _ =>
    add_nonneg zero_le_one (mul_nonneg ha (pos i j))

theorem expand (a : ℝ) (P : R → Finset C) (y : R → C → ℝ) :
    potential a P y = ∑ w : R → C, ∏ i, factor a P y i (w i) := by
  rw [← Fintype.prod_sum (factor a P y)]
  unfold potential
  refine prod_congr rfl fun i _ => ?_
  simp [factor]

/-- The chord bound on the unit interval, proved using tangent lines. -/
theorem chord {u : ℝ} (ha : 0 ≤ a) (lo : 0 ≤ u) (hi : u ≤ 1) :
    exp (u*log (1+a)) ≤ 1+a*u := by
  let b := log (1+a)
  have l := add_one_le_exp (-(u*b))
  have r := add_one_le_exp (b-u*b)
  rw [exp_neg] at l
  rw [exp_sub, show exp b = 1+a from exp_log (by positivity)] at r
  have e : 1 ≤ (1+a*u) / exp (u*b) := by
    rw [div_eq_mul_inv] at r ⊢
    linarith only [mul_le_mul_of_nonneg_left l (sub_nonneg.mpr hi),
      mul_le_mul_of_nonneg_left r lo]
  simpa [b] using (le_div_iff₀ (exp_pos _)).mp e

omit [DecidableEq R] [Fintype C] in
theorem over {P : R → Finset C} {y : R → C → ℝ} {w : R → C} {k : ℕ}
    (ha : 0 ≤ a) (ok : ∀ i, w i ∈ P i) (valid : ∀ i, y i (w i) ∈ Set.Icc (0:ℝ) 1)
    (many : (k:ℝ) ≤ ∑ i, y i (w i)) :
    (1+a)^k ≤ ∏ i, factor a P y i (w i) := by
  have l : 0 ≤ log (1+a) := log_nonneg (by linarith)
  calc
    _ = exp (k * log (1+a)) := by rw [exp_natCast_mul,exp_log (by positivity)]
    _ ≤ exp ((∑ i, y i (w i))*log (1+a)) :=
      exp_le_exp.mpr (mul_le_mul_of_nonneg_right many l)
    _ ≤ _ := by
      rw [sum_mul,exp_sum]
      apply prod_le_prod₀ (fun _ _ => (exp_pos _).le)
      intro i _
      simpa [factor,ok] using chord ha (valid i).1 (valid i).2

theorem high_cost (ha : 0 ≤ a) (P : R → Finset C) {y : R → C → ℝ}
    (pos : ∀ i j, 0 ≤ y i j) (B : Finset (R → C)) {k : ℕ}
    (hit : ∀ w ∈ B, (∀ i, w i ∈ P i) ∧ (∀ i, y i (w i) ≤ 1) ∧
      (k:ℝ) ≤ ∑ i, y i (w i)) :
    (B.card:ℝ)*(1+a)^k ≤ potential a P y := by
  rw [expand,← nsmul_eq_mul,← sum_const]
  refine le_trans (sum_le_sum (s:=B) fun w hw => over ha (hit w hw).1
    (fun i => ⟨pos i _,(hit w hw).2.1 i⟩) (hit w hw).2.2) ?_
  apply sum_le_sum_of_subset_of_nonneg (subset_univ _)
  intro w _ _
  refine prod_nonneg fun i _ => ?_
  unfold factor
  split
  · exact add_nonneg zero_le_one (mul_nonneg ha (pos _ _))
  exact le_rfl

end Knowing.SparseQueries
