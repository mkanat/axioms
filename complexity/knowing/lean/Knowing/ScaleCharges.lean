import Knowing.FanoutScales

/-! # Total charges on gates and their input wires -/

noncomputable section
namespace Knowing.Encoder
open Finset
open scoped Classical

open Blocks Hash SparseParity
variable {n B : ℕ} {A : ℝ} {U : Finset Word} {p : Word → ℝ}

def tax (U : Finset Word) (p : Word → ℝ) (B : ℕ) (A : ℝ) (j : ℕ) :=
  A/(B:ℝ)^j * (high U p B A j).card

theorem tax_sum (b : 2 ≤ B) (z : 0 ≤ A) (pos : ∀ a, 0 ≤ p a) (r : ℕ) :
    ∑ j ∈ range r, tax U p B A j ≤ 2*wt p U := by
  have eq (j : ℕ) : tax U p B A j =
      ∑ a ∈ U, if A/(B:ℝ)^j ≤ p a then A/(B:ℝ)^j else 0 := by
    rw [← sum_filter,sum_const,nsmul_eq_mul,mul_comm]; rfl
  simp_rw [eq]
  rw [sum_comm,wt,mul_sum]
  exact sum_le_sum fun a _ => (heavy_sum b z (pos a) r).trans
    (mul_le_mul_of_nonneg_left (min_le_right _ _) (by norm_num))

theorem tax_next (b : 2 ≤ B) (z : 0 ≤ A) (pos : ∀ a, 0 ≤ p a) (r : ℕ) :
    ∑ j ∈ range r, tax U p B A (j+1) ≤ 2*wt p U := by
  have h := tax_sum (U:=U) b z pos (r+1)
  rw [sum_range_succ'] at h
  exact (le_add_of_nonneg_right (by unfold tax; positivity)).trans h

theorem tail_row (b : 2 ≤ B) (z : 0 ≤ A) (pos : ∀ a, 0 ≤ p a) (r : ℕ)
    (R : Finset Word) (sub : R ⊆ U) :
    ∑ j ∈ range r, (B:ℝ)^(j+1) * wt p (R \ high U p B A (j+1)) ≤ 2*A*R.card := by
  have eq (j : ℕ) : (B:ℝ)^(j+1) * wt p (R \ high U p B A (j+1)) =
      ∑ a ∈ R, if A/(B:ℝ)^(j+1) ≤ p a then 0 else (B:ℝ)^(j+1)*p a := by
    have sets : R \ high U p B A (j+1) = R.filter fun a => ¬ A/(B:ℝ)^(j+1) ≤ p a := by
      ext a
      by_cases h : a ∈ R
      · simp [high,h,sub h]
      simp [h]
    rw [wt,sets,mul_sum,sum_filter]
    simp only [ite_not]
  simp_rw [eq]
  rw [sum_comm]
  refine (sum_le_sum (fun a (_ : a ∈ R) => (light_sum b z (pos a) r).trans
    (mul_le_mul_of_nonneg_left (min_le_left _ _) (by norm_num)))).trans_eq ?_
  rw [sum_const,nsmul_eq_mul,mul_comm]

def tailCost (v : Board n) (p : Word → ℝ) (B : ℕ) (A : ℝ) (j : ℕ) :=
  ∑ i, (B:ℝ)^(j+1)*wt p (v i \ high (sites v) p B A (j+1))

def wires (v : Board n) := ∑ i, ((v i).card:ℝ)

theorem tail_total (v : Board n) (b : 2 ≤ B) (z : 0 ≤ A) (pos : ∀ a, 0 ≤ p a) (r : ℕ) :
    ∑ j ∈ range r, tailCost v p B A j ≤ 2*A*wires v := by
  unfold tailCost wires
  rw [sum_comm,mul_sum]
  exact sum_le_sum fun i _ => tail_row b z pos r (v i)
    fun _ h => mem_biUnion.mpr ⟨i,mem_univ _,h⟩

def degreeCost (v : Board n) (p : Word → ℝ) (B : ℕ) (A : ℝ) (j : ℕ) :=
  ∑ i, ((v i ∩ band (sites v) p B A j).card:ℝ)

theorem degree_total (v : Board n) (b : 2 ≤ B) (z : 0 ≤ A) (r : ℕ) :
    ∑ j ∈ range r, degreeCost v p B A j ≤ wires v := by
  unfold degreeCost wires
  rw [sum_comm]
  refine sum_le_sum fun i _ => ?_
  let f := fun a => if a ∈ v i then (1:ℝ) else 0
  have eq (U : Finset Word) : wt f U = ((v i ∩ U).card:ℝ) := by
    unfold wt f
    rw [← sum_filter]
    rw [show U.filter (fun a => a ∈ v i) = v i ∩ U by ext; simp [and_comm]]
    simp
  have h := bands_sum (p:=p) (U:=sites v) b z f (by intro a; unfold f; split <;> norm_num) r
  simp_rw [eq] at h
  exact h.trans (Nat.cast_le.mpr (card_le_card inter_subset_left))

end Knowing.Encoder
