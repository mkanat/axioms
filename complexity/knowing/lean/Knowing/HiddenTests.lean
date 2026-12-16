import Knowing.MaskInjection

/-! # Testing a sampled panel using only the other rows -/

noncomputable section
namespace Knowing.Advice
open Finset
open scoped Classical

variable {I J B H W : Type} [Fintype I] [Fintype J] [Fintype H] [Fintype B]
  [Nonempty I] [Nonempty J] [Nonempty B] [DecidableEq J] [DecidableEq H] {K : ℕ}

omit [Nonempty J] in
theorem hidden_row (loss : I → W → Prop)
    (rare : ∀ w, K * count (fun i => loss i w) < Fintype.card I)
    (test : (J → I) → J → W)
    (blind : ∀ d j i, test (Function.update d j i) j = test d j) (j : J) :
    K * count (fun d => loss (d j) (test d j)) < Fintype.card (J → I) := by
  have each (d : J → I) :
      K * count (fun i => loss (Function.update d j i j) (test (Function.update d j i) j))
        < Fintype.card I := by
    simp only [blind,Function.update_self]
    exact rare (test d j)
  have v := sum_lt_sum_of_nonempty univ_nonempty fun d _ => each d
  rw [← mul_sum,resample j (fun d => loss (d j) (test d j)),sum_const,smul_eq_mul,card_univ,
    mul_left_comm, mul_comm (Fintype.card (J → I))] at v
  exact Nat.lt_of_mul_lt_mul_left v

/-- The excluded row's test can depend on every other row jointly.
Marks, in contrast, need not be independent of any row. -/
theorem hidden_tests (loss : I → W → Prop)
    (rare : ∀ w, K * count (fun i => loss i w) < Fintype.card I)
    (F : (J → I) → (J → Bool) → J × B → Prop)
    (mark : ∀ d, Marked (F d)) (dense : ∀ d, Dense (F d))
    (test : (J → I) → Masks H J → J → W)
    (blind : ∀ d u j i, test (Function.update d j i) u j = test d u j)
    (room : 2*lossFactor (Fintype.card H)*2^Fintype.card H ≤ Fintype.card J)
    (tiny : 2*lossFactor (Fintype.card H)*Fintype.card J ≤ K) :
    ∃ d u, Complete (F d) u ∧ ∀ j, ¬loss (d j) (test d u j) := by
  let bad := fun d u j => loss (d j) (test d u j)
  let fail := fun d u => ∃ j, bad d u j
  have few (u : Masks H J) : K*count (fun d => fail d u) <
      Fintype.card J * Fintype.card (J → I) := by
    refine lt_of_le_of_lt (Nat.mul_le_mul_left K (count_union (fun d j => bad d u j))) ?_
    rw [mul_sum]
    have v := sum_lt_sum_of_nonempty univ_nonempty fun j _ =>
      hidden_row loss rare (fun d => test d u) (fun d => blind d u) j
    rwa [sum_const,card_univ,smul_eq_mul] at v
  by_contra! all
  have many (d : J → I) : Fintype.card (Masks H J) ≤
      2*lossFactor (Fintype.card H) * count (fail d) :=
    (many_complete (H:=H) (mark d) (dense d) room).trans
      (Nat.mul_le_mul_left _ (count_mono (all d)))
  have u := sum_le_sum (s:=univ) fun d _ => many d
  rw [sum_const,card_univ,smul_eq_mul,← mul_sum,count_swap] at u
  have v := sum_lt_sum_of_nonempty univ_nonempty fun t _ => few t
  rw [sum_const,card_univ,smul_eq_mul,← mul_sum] at v
  apply v.not_ge
  calc
    _ = Fintype.card J * (Fintype.card (J → I) * Fintype.card (Masks H J)) := by ring
    _ ≤ _ := Nat.mul_le_mul_left _ u
    _ ≤ _ := by
      rw [← mul_assoc,mul_comm (Fintype.card J)]
      exact Nat.mul_le_mul_right _ tiny

end Knowing.Advice
