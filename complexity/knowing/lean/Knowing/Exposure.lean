import Knowing.IndependentTests
import Knowing.SharedProof

/-! # Exact probabilities for finite uniform experiments -/

noncomputable section
namespace Knowing.RowSearch
open Finset
open scoped Classical

open Advice
variable {X V : Type} [Fintype X]

def chance (P : X → Prop) : ℝ := (count P : ℝ) / Fintype.card X

theorem chance_nonneg (P : X → Prop) : 0 ≤ chance P := by unfold chance; positivity

theorem chance_mono {P Q : X → Prop} (sub : ∀ x, P x → Q x) : chance P ≤ chance Q := by
  apply div_le_div_of_nonneg_right _ (by positivity)
  exact_mod_cast count_mono sub

theorem chance_union (S : Finset V) (P : V → X → Prop) :
    chance (fun x => ∃ v ∈ S, P v x) ≤ ∑ v ∈ S, chance (P v) := by
  unfold chance
  rw [← sum_div]
  apply div_le_div_of_nonneg_right _ (by positivity)
  exact_mod_cast count_sum S P

theorem chance_bound (S : Finset V) (P : V → X → Prop) {p : ℝ}
    (cap : ∀ v ∈ S, chance (P v) ≤ p) :
    chance (fun x => ∃ v ∈ S, P v x) ≤ S.card * p :=
  (chance_union S P).trans ((sum_le_sum cap).trans_eq (by rw [sum_const,nsmul_eq_mul]))

theorem avoid [Nonempty X] (P Q : X → Prop) (small : chance P + chance Q < 1) :
    ∃ x, ¬P x ∧ ¬Q x := by
  by_contra! bad
  have mass : Fintype.card X ≤ count P + count Q := by
    unfold count
    rw [← sum_add_distrib,← card_univ]
    apply le_trans (le_of_eq (by simp : (univ : Finset X).card = ∑ _ : X, (1:ℕ)))
    exact sum_le_sum fun i _ => by by_cases h : P i <;> simp [h,bad]
  apply small.not_ge
  unfold chance
  rw [← add_div,le_div_iff₀ (by exact_mod_cast Fintype.card_pos (α:=X)),one_mul]
  exact_mod_cast mass

variable [Fintype V] [DecidableEq V]

theorem chance_pi (P : V → X → Prop) :
    chance (fun f : V → X => ∀ v, P v (f v)) = ∏ v, chance (P v) := by
  unfold chance
  rw [count_pi,Fintype.card_fun,Nat.cast_pow,prod_div_distrib,prod_const,card_univ,Nat.cast_prod]

theorem chance_on [Nonempty X] (S : Finset V) (P : V → X → Prop) :
    chance (fun f : V → X => ∀ v ∈ S, P v (f v)) = ∏ v ∈ S, chance (P v) := by
  have e (v : V) : chance (fun x : X => v ∈ S → P v x) =
      if v ∈ S then chance (P v) else 1 := by
    by_cases m : v ∈ S
    · simp [m]
    simp [m,chance,count,show (Fintype.card X : ℝ) ≠ 0 by exact_mod_cast Fintype.card_ne_zero]
  rw [chance_pi (fun v x => v ∈ S → P v x)]
  simp_rw [e]
  rw [← prod_filter,filter_mem_eq_inter,univ_inter]

end Knowing.RowSearch
