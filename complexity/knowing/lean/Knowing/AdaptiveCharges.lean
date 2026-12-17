import Knowing.CellUpdates

/-! # A tail bound for adaptively chosen, capped weights -/

noncomputable section
namespace Knowing.SparseQueries
open Finset
open scoped Classical

variable {R C : Type} [Fintype R] [DecidableEq R] [Fintype C] [DecidableEq C]
    {a ρ D : ℝ} {P : R → Finset C} {y : R → C → ℝ} {k : ℕ}
    {B : Finset (R → C)}

/-- Each leaf lists the words counted there. Branches may have
different weights and revelation orders. The third index is an upper
bound on total *future* load on every path, in units of the cap. -/
inductive Plan (ρ : ℝ) (k : ℕ) :
    (R → Finset C) → (R → C → ℝ) → ℝ → Finset (R → C) → Prop
  | finish {P : R → Finset C} {y : R → C → ℝ} {D : ℝ} {B : Finset (R → C)} (hd : 0 ≤ D)
      (hit : ∀ w ∈ B, (∀ i, w i ∈ P i) ∧ (∀ i, y i (w i) ≤ 1) ∧
        (k:ℝ) ≤ ∑ i, y i (w i)) : Plan ρ k P y D B
  | read {P : R → Finset C} {y : R → C → ℝ} {D : ℝ} {A B : Finset (R → C)}
      (i : R) (S U : Finset C) (split : P i = S ∪ U)
      (dis : Disjoint S U)
      (yes : Plan ρ k (Function.update P i S) y D A)
      (no : Plan ρ k (Function.update P i U) y D B) :
      Plan ρ k P y D (A ∪ B)
  | add {P : R → Finset C} {y : R → C → ℝ} {D : ℝ} {B : Finset (R → C)}
      (i : R) (j : C) (d : ℝ) (hd : 0 ≤ d)
      (allowed : j ∈ P i → 1 ≤ ρ * (P i).card)
      (next : Plan ρ k P (loadCell y i j d) D B) : Plan ρ k P y (D+d) B

theorem tail_at (hr : 0 ≤ ρ) (ha : 0 ≤ a) (plan : Plan ρ k P y D B)
    (pos : ∀ r c, 0 ≤ y r c) :
    (B.card:ℝ)*(1+a)^k ≤ Real.exp (ρ*a*D) * potential a P y := by
  induction plan with
  | @finish P y D B hd hit =>
    refine (high_cost ha P pos B hit).trans ?_
    exact le_mul_of_one_le_left (potential.nonneg ha P pos)
      (Real.one_le_exp (by positivity))
  | @read P y D A B i S U split dis _ _ ih₁ ih₂ =>
    have cards : ((A ∪ B).card:ℝ) ≤ A.card + (B.card:ℝ) := by
      exact_mod_cast card_union_le A B
    refine (mul_le_mul_of_nonneg_right cards
      (show 0 ≤ (1+a)^k by positivity)).trans ?_
    rw [add_mul,← reveal a P y i S U split dis,mul_add]
    exact add_le_add (ih₁ pos) (ih₂ pos)
  | @add P y D B i j d hd allowed _ ih =>
    refine (ih (load_nonneg i j hd pos)).trans ?_
    rw [mul_add,Real.exp_add,mul_assoc (Real.exp _)]
    exact mul_le_mul_of_nonneg_left (charge i j ha hd hr pos allowed)
      (Real.exp_pos _).le

/-- Counting measure. Zero initial potential occurs for an impossible
transcript. The total number of inputs is the product of pool sizes. -/
theorem tail (hr : 0 ≤ ρ) (ha : 0 ≤ a) (plan : Plan ρ k P (fun _ _ => 0) D B) :
    (B.card:ℝ)*(1+a)^k ≤ Real.exp (ρ*a*D) * ∏ i, ((P i).card:ℝ) := by
  simpa [potential] using tail_at hr ha plan (fun _ _ => le_rfl)

end Knowing.SparseQueries
