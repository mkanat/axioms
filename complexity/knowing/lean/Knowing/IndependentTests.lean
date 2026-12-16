import Knowing.TestWeights
import Knowing.Switching

/-! # Exact counts on finite product spaces -/

noncomputable section
namespace Knowing.Advice
open Finset
open scoped Classical

variable {J I : Type} [Fintype J] [Fintype I] {a B : ℕ}

theorem count_prod (P : I × J → Prop) :
    count P = ∑ i, count fun j => P (i,j) := by
  unfold count
  rw [Fintype.sum_prod_type]

theorem count_pi [DecidableEq J] (P : J → I → Prop) :
    count (fun r : J → I => ∀ j, P j (r j)) = ∏ j, count (P j) := by
  simp_rw [count_card]
  rw [← Fintype.card_piFinset]
  congr 1
  ext r
  simp

/-- Replacing a single draw by a fresh value and counting successes
over all choices of the replacement. -/
theorem resample [DecidableEq J] (j : J) (P : (J → I) → Prop) :
    (∑ t, count fun i => P (Function.update t j i)) = Fintype.card I * count P := by
  exact Inversions.recount j (fun t => if P t then 1 else 0)

theorem marginal [DecidableEq J] (j : J) (P : I → Prop) :
    Fintype.card I * count (fun r : J → I => P (r j)) =
      Fintype.card (J → I) * count P := by
  rw [← resample j]
  simp [Function.update_self]

theorem plentiful (w : I → ℕ) (p : 0 < a) (ub : ∀ i, w i ≤ a)
    (many : 2*(Fintype.card I * a) ≤ B * ∑ i, w i) :
    Fintype.card I ≤ B * count (fun i => a ≤ B*w i) := by
  have e (i : I) : B*w i ≤ a + a*B*(if a ≤ B*w i then 1 else 0) := by
    split
    · rw [mul_one,mul_comm a B]
      exact (Nat.mul_le_mul_left _ (ub i)).trans (by omega)
    omega
  have u := sum_le_sum (s:=univ) fun i _ => e i
  rw [← mul_sum,sum_add_distrib,sum_const,smul_eq_mul,card_univ,← mul_sum] at u
  have g : Fintype.card I*a ≤ a*B*count (fun i => a ≤ B*w i) := by
    rw [count_card,card_filter]
    omega
  apply Nat.le_of_mul_le_mul_left _ p
  rwa [← mul_assoc,mul_comm a (Fintype.card I)]

/-- Independent samples detect a frequent event on a large
fraction of the samples. No concentration bound is needed. -/
theorem repeated [Nonempty I] (P : I → Prop) (p : 0 < a)
    (many : 2 * Fintype.card I ≤ B * count P) :
    Fintype.card (Fin a → I) ≤
      B * count (fun r : Fin a → I => a ≤ B * count (fun j => P (r j))) := by
  refine plentiful (fun r : Fin a → I => count (fun j => P (r j))) p
    (fun r => by simpa using count_cap (fun j => P (r j))) ?_
  rw [count_swap]
  apply Nat.le_of_mul_le_mul_left _ (Fintype.card_pos (α:=I))
  rw [mul_left_comm _ B,mul_sum]
  simp_rw [marginal]
  rw [sum_const,card_univ,Fintype.card_fin,smul_eq_mul]
  exact (le_of_eq (by ring :
    Fintype.card I * (2*(Fintype.card (Fin a → I)*a)) =
    (Fintype.card (Fin a → I)*a)*(2*Fintype.card I))).trans
    ((Nat.mul_le_mul_left _ many).trans_eq (by ring))

theorem count_congr {P Q : I → Prop} (e : ∀ i, P i ↔ Q i) : count P = count Q :=
  congrArg count (funext fun i => propext (e i))

omit [Fintype I] in
theorem count_sum {X : Type} [Fintype X] (S : Finset I) (P : I → X → Prop) :
    count (fun x => ∃ i ∈ S, P i x) ≤ ∑ i ∈ S, count (P i) := by
  simp_rw [count_card]
  exact (card_le_card (show _ ⊆ S.biUnion (fun i => univ.filter (P i)) from by
    intro x hx
    obtain ⟨m,i,hi,h⟩ := mem_filter.mp hx
    exact mem_biUnion.mpr ⟨i,hi,mem_filter.mpr ⟨m,h⟩⟩)).trans card_biUnion_le

end Knowing.Advice
