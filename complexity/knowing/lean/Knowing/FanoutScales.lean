import Knowing.GateWeight

/-! # Two geometric estimates and a disjoint-band identity -/

noncomputable section
namespace Knowing.Encoder
open Finset
open scoped Classical

open Blocks Hash SparseParity

variable {B r : ℕ} {A y : ℝ}

theorem half_step (b : 2 ≤ B) (z : 0 ≤ A) : 2*(A/(B:ℝ)) ≤ A := by
  have bb : (2:ℝ) ≤ B := by exact_mod_cast b
  rw [← mul_div_assoc,div_le_iff₀ (by linarith : (0:ℝ) < B)]
  rw [mul_comm]
  exact mul_le_mul_of_nonneg_left bb z

theorem heavy_sum (b : 2 ≤ B) (z : 0 ≤ A) (p : 0 ≤ y) (r : ℕ) :
    (∑ j ∈ range r, if A / (B:ℝ)^j ≤ y then A / (B:ℝ)^j else 0) ≤ 2 * min A y := by
  induction r generalizing A with
  | zero => simp only [range_zero,sum_empty]; exact mul_nonneg (by norm_num) (le_min z p)
  | succ r ih =>
    rw [sum_range_succ']
    simp_rw [pow_succ',div_mul_eq_div_div]
    have e := ih (A:=A/B) (by positivity)
    simp only [pow_zero,div_one]
    split
    next yes =>
      rw [min_eq_left yes]
      linarith [min_le_left (A/(B:ℝ)) y,half_step b z]
    next no =>
      rw [min_eq_right (le_of_not_ge no)]
      linarith [min_le_right (A/(B:ℝ)) y]

theorem light_sum (b : 2 ≤ B) (z : 0 ≤ A) (p : 0 ≤ y) (r : ℕ) :
    (∑ j ∈ range r, if A / (B:ℝ)^(j+1) ≤ y then 0 else (B:ℝ)^(j+1)*y)
      ≤ 2 * min A ((B:ℝ)^r*y) := by
  have bb : (2:ℝ) ≤ B := by exact_mod_cast b
  have bp : (0:ℝ) < B := by linarith
  induction r with
  | zero =>
    simp only [range_zero,sum_empty,pow_zero,one_mul]
    exact mul_nonneg (by norm_num) (le_min z p)
  | succ r ih =>
    rw [sum_range_succ]
    simp only [div_le_iff₀ (by positivity : (0:ℝ) < B^(r+1)),mul_comm y ((B:ℝ)^(r+1))]
    split
    next yes =>
      rw [min_eq_left yes]
      linarith [min_le_left A ((B:ℝ)^r*y)]
    next no =>
      rw [min_eq_right (le_of_not_ge no)]
      have le := mul_le_mul_of_nonneg_right bb (by positivity : 0 ≤ (B:ℝ)^r*y)
      rw [pow_succ',mul_assoc (B:ℝ)]
      linarith [min_le_right A ((B:ℝ)^r*y)]

def high (U : Finset Word) (p : Word → ℝ) (B : ℕ) (A : ℝ) (j : ℕ) :=
  U.filter fun a => A / (B:ℝ)^j ≤ p a

def band (U : Finset Word) (p : Word → ℝ) (B : ℕ) (A : ℝ) (j : ℕ) :=
  high U p B A (j+1) \ high U p B A j

variable {U : Finset Word} {p : Word → ℝ}

theorem higher (b : 2 ≤ B) (z : 0 ≤ A) (j : ℕ) :
    high U p B A j ⊆ high U p B A (j+1) := by
  intro a ha
  obtain ⟨h,e⟩ := mem_filter.mp ha
  refine mem_filter.mpr ⟨h,le_trans ?_ e⟩
  have bp : (1:ℝ) ≤ B := by exact_mod_cast (by omega : 1 ≤ B)
  exact div_le_div_of_nonneg_left z (by positivity) (pow_le_pow_right₀ bp (by omega))

theorem bands_sum (b : 2 ≤ B) (z : 0 ≤ A) (f : Word → ℝ) (pos : ∀ a, 0 ≤ f a) (r : ℕ) :
    ∑ j ∈ range r, wt f (band U p B A j) ≤ wt f U := by
  have eq (j : ℕ) : wt f (band U p B A j) =
      wt f (high U p B A (j+1)) - wt f (high U p B A j) := by
    exact eq_sub_of_add_eq (sum_sdiff (higher b z j))
  simp_rw [eq]
  rw [sum_range_sub (fun j => wt f (high U p B A j))]
  exact (sub_le_self _ (sum_nonneg fun a _ => pos a)).trans (wt_mono pos (filter_subset ..))

end Knowing.Encoder
