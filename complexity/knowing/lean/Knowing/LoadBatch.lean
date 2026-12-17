import Knowing.ProbeLedger

/-! # Adding a simultaneous batch of charges to a decision tree -/

noncomputable section
namespace Knowing.SparseQueries
open Finset
open scoped Classical

variable {R C : Type} [Fintype R] [DecidableEq R] [Fintype C] [DecidableEq C]
    {D E ρ : ℝ} {P : R → Finset C} {k : ℕ} {B : Finset (R → C)}
    {y d : R → C → ℝ}

omit [Fintype C] in
theorem Plan.pad (plan : Plan ρ k P y D B) (more : D ≤ E) : Plan ρ k P y E B := by
  induction plan generalizing E with
  | finish hd hit => exact .finish (hd.trans more) hit
  | read i S U split dis _ _ left right =>
    exact .read i S U split dis (left more) (right more)
  | @add P y D B i j d hd ok _ next =>
    have le : D ≤ E-d := le_sub_iff_add_le.mpr more
    simpa only [sub_add_cancel] using Plan.add i j d hd ok (next le)

omit [Fintype C] in
private theorem batch_aux (s : Finset (R × C)) (pos : ∀ i j, 0 ≤ d i j)
    (ok : ∀ i j, d i j ≠ 0 → j ∈ P i → 1 ≤ ρ * (P i).card)
    (plan : Plan ρ k P (fun i j => y i j + if (i,j) ∈ s then d i j else 0) D B) :
    Plan ρ k P y (D + ∑ p ∈ s, d p.1 p.2) B := by
  induction s using Finset.induction_on generalizing y with
  | empty => simpa using plan
  | @insert p s outside ih =>
    obtain ⟨i,j⟩ := p
    rw [sum_insert outside,add_comm (d i j),← add_assoc]
    have eq : (fun r c => y r c + if (r,c) ∈ insert (i,j) s then d r c else 0) =
        (fun r c => loadCell y i j (d i j) r c + if (r,c) ∈ s then d r c else 0) := by
      funext r c
      by_cases er : r = i
      · subst r
        by_cases ec : c = j
        · subst c
          simp [loadCell,outside]
        simp [loadCell,ec]
      simp [loadCell,er]
    rw [eq] at plan
    have z := ih plan
    by_cases zero : d i j = 0
    · have h : loadCell y i j (d i j) = y := by simp [loadCell,zero]
      rw [h] at z
      rwa [zero,add_zero]
    exact .add i j _ (pos i j) (ok i j zero) z

theorem Plan.batch (pos : ∀ i j, 0 ≤ d i j)
    (ok : ∀ i j, d i j ≠ 0 → j ∈ P i → 1 ≤ ρ * (P i).card)
    (budget : D + ∑ i, ∑ j, d i j ≤ E)
    (plan : Plan ρ k P (fun i j => y i j + d i j) D B) : Plan ρ k P y E B := by
  have h := batch_aux (y:=y) (D:=D) (k:=k) (B:=B) univ pos ok (by simpa)
  rw [Fintype.sum_prod_type] at h
  exact h.pad budget

end Knowing.SparseQueries
