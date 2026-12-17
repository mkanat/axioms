import Knowing.ScaleCharges

/-! # Simultaneous averaging over scales and input rows -/

noncomputable section
namespace Knowing.Encoder
open Finset
open scoped Classical

variable {I : Type} {U : Finset I} {k : ℕ}

def fails (U : Finset I) (P : I → Prop) := U.filter fun i => ¬P i

def Usually (U : Finset I) (k : ℕ) (P : I → Prop) := k*(fails U P).card ≤ U.card

theorem by_budget {P : I → Prop} (f : I → ℝ) (a : ℝ) (pos : 0 < a)
    (nonneg : ∀ i, 0 ≤ f i) (test : ∀ i, f i ≤ a → P i)
    (bound : k*(∑ i ∈ U, f i) ≤ U.card * a) : Usually U k P := by
  have lo : ((fails U P).card:ℝ) * a ≤ ∑ i ∈ U, f i := by
    rw [← nsmul_eq_mul,← sum_const]
    refine (sum_le_sum (s:=fails U P) (g:=f) (fun i hi => ?_)).trans
      (sum_le_sum_of_subset_of_nonneg (filter_subset ..) fun j _ _ => nonneg j)
    exact (lt_of_not_ge (fun h => (mem_filter.mp hi).2 (test i h))).le
  have h := (mul_le_mul_of_nonneg_left lo (Nat.cast_nonneg k)).trans bound
  rw [← mul_assoc] at h
  unfold Usually
  exact_mod_cast le_of_mul_le_mul_right h pos

theorem eight_average {r : ℕ} (hr : 0 < r) (f : ℕ → ℝ) (a : ℝ) (pos : 0 < a)
    (nonneg : ∀ i, 0 ≤ f i) (total : ∑ i ∈ range r, f i ≤ a) :
    Usually (range r) 8 (fun j => (r:ℝ)*f j ≤ 8*a) := by
  have pr := (Nat.cast_pos (α:=ℝ)).mpr hr
  apply by_budget f (8*a/r) (by positivity) nonneg
  · intro i hi
    rw [mul_comm]
    exact (le_div_iff₀ pr).mp hi
  rw [card_range,mul_div_cancel₀ _ pr.ne']
  push_cast
  linarith

theorem five_costs {P Q R S T : I → Prop} (pos : 0 < U.card)
    (a : Usually U 8 P) (b : Usually U 8 Q) (c : Usually U 8 R)
    (d : Usually U 8 S) (e : Usually U 8 T) :
    ∃ i ∈ U, P i ∧ Q i ∧ R i ∧ S i ∧ T i := by
  by_contra no
  have sub : U ⊆ fails U P ∪ (fails U Q ∪ (fails U R ∪ (fails U S ∪ fails U T))) := by
    intro i hi
    simp only [mem_union,fails,mem_filter,hi,true_and]
    by_contra! all
    exact no ⟨i,hi,all⟩
  have size := card_le_card sub
  have h := card_union_le (fails U P) (fails U Q ∪ (fails U R ∪ (fails U S ∪ fails U T)))
  have g := card_union_le (fails U Q) (fails U R ∪ (fails U S ∪ fails U T))
  have f := card_union_le (fails U R) (fails U S ∪ fails U T)
  have j := card_union_le (fails U S) (fails U T)
  unfold Usually at *
  omega

theorem two_costs {P Q : I → Prop} (a : Usually U 4 P) (b : Usually U 4 Q) :
    ∃ V ⊆ U, U.card ≤ 2*V.card ∧ ∀ i ∈ V, P i ∧ Q i := by
  let V := U.filter fun i => P i ∧ Q i
  refine ⟨V,filter_subset ..,?_,fun i hi => (mem_filter.mp hi).2⟩
  have sub : U ⊆ V ∪ (fails U P ∪ fails U Q) := by
    intro i hi
    simp only [V,mem_union,fails,mem_filter,hi,true_and]
    tauto
  unfold Usually at *
  have h := (card_le_card sub).trans (card_union_le ..)
  have g := card_union_le (fails U P) (fails U Q)
  omega

end Knowing.Encoder
