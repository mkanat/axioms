import Mathlib.LinearAlgebra.Matrix.Determinant.Basic
import Mathlib.Algebra.Polynomial.Roots
import Mathlib.Algebra.Polynomial.BigOperators

/-! # Paying for repeated rows at an interpolation point -/

noncomputable section
namespace Knowing.Deform
open Finset Polynomial
open scoped Classical

variable {F I J K : Type} [Field F] [Fintype I] [DecidableEq I] [Fintype J]

/-- Expand each row separately. If the determinant is nonzero, at least one
choice of independent rows spends at most its order of vanishing. -/
theorem cheap (t : F) (A : Matrix I I F[X]) (nz : A.det ≠ 0)
    (c : I → J → F[X]) (w : I → J → ℕ) (v : I → J → I → F[X])
    (row : ∀ i y, A i y = ∑ j, c i j * v i j y)
    (cost : ∀ i j, (X - C t) ^ w i j ∣ c i j) :
    ∃ f : I → J, (Matrix.of fun i => v i (f i)).det ≠ 0 ∧
      ∑ i, w i (f i) ≤ rootMultiplicity t A.det := by
  let B (f : I → J) : Matrix I I F[X] := Matrix.of fun i => v i (f i)
  have expansion : A.det = ∑ f : I → J, (∏ i, c i (f i)) * (B f).det := by
    let g (i : I) (j : J) (y : I) := c i j * v i j y
    have a : A = Matrix.of fun i => ∑ j, g i j := by
      apply Matrix.ext
      intro i y
      simpa [g, Finset.sum_apply] using row i y
    rw [a]
    refine (Matrix.detRowAlternating.toMultilinearMap.map_sum
      (α := fun _ : I => J) g).trans ?_
    exact sum_congr rfl fun f _ => Matrix.det_mul_column (fun i => c i (f i)) (B f)
  by_contra! bad
  apply pow_rootMultiplicity_not_dvd nz t
  conv_rhs => rw [expansion]
  apply dvd_sum
  intro f _
  by_cases inj : (B f).det ≠ 0
  · apply dvd_mul_of_dvd_left
    refine (pow_dvd_pow _ (bad f inj)).trans ?_
    rw [← prod_pow_eq_pow_sum]
    exact prod_dvd_prod_of_dvd _ _ fun i _ => cost i (f i)
  · rw [not_ne_iff.mp inj,mul_zero]
    exact dvd_zero _

/-- Expand each row separately. If the determinant is nonzero, at least one
choice of distinct row labels spends at most its order of vanishing. -/
theorem light (t : F) (A : Matrix I I F[X]) (nz : A.det ≠ 0)
    (c : I → J → F[X]) (k : I → J → K) (w : I → J → ℕ) (v : K → I → F[X])
    (row : ∀ i y, A i y = ∑ j, c i j * v (k i j) y)
    (cost : ∀ i j, (X - C t) ^ w i j ∣ c i j) :
    ∃ f : I → J, Function.Injective (fun i => k i (f i)) ∧
      ∑ i, w i (f i) ≤ rootMultiplicity t A.det := by
  obtain ⟨f,nz',paid⟩ := cheap t A nz c w (fun i j => v (k i j)) row cost
  refine ⟨f,?_,paid⟩
  intro i j e
  by_contra ne
  exact nz' (Matrix.det_zero_of_row_eq ne (congrArg v e))

theorem totalOrder (p : F[X]) (s : Finset F) : ∑ t ∈ s, rootMultiplicity t p ≤ p.natDegree := by
  let r := p.roots
  simp_rw [← count_roots]
  have h : (∑ t ∈ s ∪ r.toFinset, r.count t) = r.card :=
    Multiset.sum_count_eq_card fun _ ht => mem_union_right _ (Multiset.mem_toFinset.mpr ht)
  exact (sum_le_sum_of_subset (subset_union_left (s₂ := r.toFinset))).trans
    (h.le.trans p.card_roots')

theorem degree_det (A : Matrix I I F[X]) {d : ℕ} (h : ∀ i j, (A i j).natDegree ≤ d) :
    A.det.natDegree ≤ Fintype.card I * d := by
  rw [Matrix.det_apply']
  apply natDegree_sum_le_of_forall_le
  intro σ _
  refine (natDegree_mul_le.trans ?_)
  rw [natDegree_intCast, zero_add]
  exact (natDegree_prod_le _ _).trans ((sum_le_sum fun i _ => h (σ i) i).trans (by simp))

end Knowing.Deform
