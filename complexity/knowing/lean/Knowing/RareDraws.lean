import Knowing.ScaleUnion
import Knowing.IndependentTests

/-! # A uniform bound on many rare events in independent draws -/

noncomputable section
namespace Knowing.PublicFilter
open Finset
open scoped Classical

open Knowing.Advice
variable {I Ω : Type} [Fintype I] [DecidableEq I] [Fintype Ω] (P : Ω → Prop)
    {k t : ℕ}

def every (S : Finset I) := univ.filter (fun w : I → Ω => ∀ i ∈ S, P (w i))

theorem exact_all (S : Finset I) :
    (every P S).card = (count P)^S.card * (Fintype.card Ω)^(Fintype.card I-S.card) := by
  let A := fun i : I => fun z => i ∈ S → P z
  have e : (every P S).card = count (fun w : I → Ω => ∀ i, A i (w i)) := by
    rw [count_card]
    rfl
  rw [e,count_pi A,← prod_mul_prod_compl S]
  have left (i : I) (hi : i ∈ S) : count (A i) = count P := by simp [A,hi]
  have right (i : I) (hi : i ∈ Sᶜ) : count (A i) = Fintype.card Ω := by
    simp [A,mem_compl.mp hi,count]
  rw [prod_congr rfl left,prod_congr rfl right,prod_const,prod_const,card_compl]

def atLeast (P : Ω → Prop) (I : Type) [Fintype I] [DecidableEq I] (t : ℕ) :=
  univ.filter fun w : I → Ω => t ≤ #(univ.filter fun i => P (w i))

theorem rare (low : k * count P ≤ Fintype.card Ω) (t : ℕ) (I : Type) [Fintype I] [DecidableEq I] :
    k^t * (atLeast P I t).card ≤ 2^(Fintype.card I) * Fintype.card (I → Ω) := by
  let sets := powersetCard t (univ : Finset I)
  have sub : atLeast P I t ⊆ sets.biUnion (every P) := by
    intro w hw
    obtain ⟨s,hs,st⟩ := exists_subset_card_eq (mem_filter.mp hw).2
    exact mem_biUnion.mpr ⟨s,mem_powersetCard.mpr ⟨subset_univ _,st⟩,
      mem_filter.mpr ⟨mem_univ _,fun i hi => (mem_filter.mp (hs hi)).2⟩⟩
  have one (s : Finset I) (hs : s ∈ sets) :
      k^t * (every P s).card ≤ Fintype.card (I → Ω) := by
    have st := (mem_powersetCard.mp hs).2
    rw [exact_all,← st,← mul_assoc,← mul_pow,Fintype.card_fun]
    refine (Nat.mul_le_mul_right _ (Nat.pow_le_pow_left low _)).trans_eq ?_
    rw [← pow_add,Nat.add_sub_of_le (card_le_univ s)]
  have few : sets.card ≤ 2^(Fintype.card I) :=
    (card_le_card (show sets ⊆ univ.powerset from fun _ _ => mem_powerset.mpr
      (subset_univ _))).trans_eq (by simp)
  refine (Nat.mul_le_mul_left _ ((card_le_card sub).trans card_biUnion_le)).trans ?_
  rw [mul_sum]
  refine (sum_le_sum one).trans ?_
  rw [sum_const,Nat.nsmul_eq_mul]
  exact Nat.mul_le_mul_right _ few

end Knowing.PublicFilter
