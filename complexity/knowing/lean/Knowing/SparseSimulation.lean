import Knowing.HybridProbes

/-! # Learning sufficiently heavy positive answers in a sparse row table -/

noncomputable section
namespace Knowing.MarkedOracle
open Finset
open scoped Classical

namespace Hybrid

variable {K : Type} [Fintype K] [DecidableEq K] {δ q : ℝ}

/-- p S k is the total mass of queries addressed to k in the tentative
run whose only positive sparse entries are the already discovered S. -/
structure Profile (K : Type) [Fintype K] (q : ℝ) where
  p : Finset K → K → ℝ
  nonneg : ∀ S k, 0 ≤ p S k
  budget : ∀ S, ∑ k, p S k ≤ q

namespace Profile
variable (p : Profile K q) (A : Finset K)

def heavy (S : Finset K) (δ : ℝ) := univ.filter (fun k => δ ≤ p.p S k)

omit [DecidableEq K] in
theorem count (S : Finset K) : (p.heavy S δ).card * δ ≤ q := by
  calc
    _ = ∑ _k ∈ p.heavy S δ, δ := by simp
    _ ≤ ∑ k ∈ p.heavy S δ, p.p S k :=
      sum_le_sum fun _ h => (mem_filter.mp h).2
    _ ≤ ∑ k, p.p S k :=
      sum_le_sum_of_subset_of_nonneg (subset_univ _) (fun k _ _ => p.nonneg S k)
    _ ≤ _ := p.budget S

def round (δ : ℝ) (S : Finset K) := S ∪ (p.heavy S δ ∩ A)

def learn (δ : ℝ) : ℕ → Finset K → Finset K
  | 0, S => S
  | n+1, S => learn δ n (p.round A δ S)

theorem finished {n : ℕ} {S : Finset K} (sub : S ⊆ A) (enough : A.card ≤ S.card + n) :
    p.learn A δ n S ⊆ A ∧ p.round A δ (p.learn A δ n S) = p.learn A δ n S := by
  induction n generalizing S with
  | zero =>
    have eq := eq_of_subset_of_card_le sub (by omega)
    simp [learn,round,eq]
  | succ n ih =>
    rw [learn]
    have stays : p.round A δ S ⊆ A := union_subset sub inter_subset_right
    by_cases h : p.round A δ S = S
    · rw [h]
      have fix (m : ℕ) : p.learn A δ m S = S := by
        induction m with
        | zero => rfl
        | succ m h' => rw [learn,h,h']
      rw [fix]
      exact ⟨sub,h⟩
    have strict : S.card < (p.round A δ S).card := by
      by_contra! no
      exact h (eq_of_subset_of_card_le subset_union_left no).symm
    exact ih stays (by omega)

theorem residual (pos : 0 ≤ δ) :
    let S := p.learn A δ A.card ∅
    ∑ k ∈ A \ S, p.p S k ≤ (A.card:ℝ)*δ := by
  intro S
  have fixed : p.round A δ S = S := (p.finished (n:=A.card) (δ:=δ) A (empty_subset _) (by simp)).2
  calc
    _ ≤ ∑ _k ∈ A \ S, δ := by
      apply sum_le_sum
      intro k h
      obtain ⟨yes,no⟩ := mem_sdiff.mp h
      by_contra! more
      have here : k ∈ p.round A δ S := mem_union_right _ (mem_inter.mpr
        ⟨mem_filter.mpr ⟨mem_univ _,more.le⟩,yes⟩)
      exact no (fixed ▸ here)
    _ ≤ _ := by
      rw [sum_const,nsmul_eq_mul]
      exact mul_le_mul_of_nonneg_right (Nat.cast_le.mpr (card_le_card sdiff_subset)) pos

end Profile

end Hybrid

end Knowing.MarkedOracle
