import Knowing.DetectorChoice

/-! # At least half the maps isolate many bins -/

noncomputable section
namespace Knowing.Encoder
open Finset
open scoped Classical

open Hash Batch SparseParity

variable {I : Type} [Fintype I] {n m d g B : ℕ}

theorem many_bad (P : I → Prop) (m : ℕ) :
    Advice.count (fun f : Fin (2*m) → I => m ≤ Advice.count fun i => P (f i)) ≤
      2^(2*m) * (Advice.count P ^m * Fintype.card I ^m) := by
  let U := (univ : Bits (2*m)).powersetCard m
  let Q := fun (s : Bits (2*m)) (f : Fin (2*m) → I) => ∀ i, i ∈ s → P (f i)
  have one (s) (h : s ∈ U) : Advice.count (Q s) =
      Advice.count P ^m * Fintype.card I ^m := by
    have eq := (mem_powersetCard.mp h).2
    have a (i) : Advice.count (fun x => i ∈ s → P x) =
        if i ∈ s then Advice.count P else Fintype.card I := by
      by_cases h : i ∈ s
      · simp [h]
      simp [h,Advice.count]
    unfold Q
    rw [Advice.count_pi (fun i x => i ∈ s → P x)]
    simp_rw [a]
    rw [← prod_mul_prod_compl s]
    rw [prod_ite_of_true (fun i hi => hi),prod_ite_of_false (fun i hi => mem_compl.mp hi),
      prod_const,prod_const,card_compl,Fintype.card_fin,eq,show 2*m-m=m by omega]
  have upper : U.card ≤ 2^(2*m) := by
    have sub : U ⊆ (univ : Bits (2*m)).powerset :=
      fun s h => mem_powerset.mpr (mem_powersetCard.mp h).1
    simpa only [card_powerset,card_univ,Fintype.card_fin] using card_le_card sub
  refine (Advice.count_mono (Q:=fun f => ∃ s ∈ U, Q s f) ?_).trans
    ((Advice.count_sum U Q).trans ?_)
  · intro f h
    rw [Advice.count_card] at h
    obtain ⟨s,sub,eq⟩ := exists_subset_card_eq h
    exact ⟨s,mem_powersetCard.mpr ⟨subset_univ _,eq⟩,fun i hi => (mem_filter.mp (sub hi)).2⟩
  rw [sum_congr rfl one,sum_const,smul_eq_mul]
  exact Nat.mul_le_mul_right _ upper

def depleted (s : Bits n) (f : Fin (2*(16*d)) → Draw n B) :=
  16*d ≤ Advice.count fun i => missed s (f i)

theorem depleted_count (s : Bits n) (ne : s.Nonempty) (pos : 0 < B) (base : 2 ≤ g)
    (size : 16*(256*g)*s.card ≤ B) (fit : n ≤ g^d) :
    (n^s.card)^4 * Advice.count (depleted (d:=d) (B:=B) s) ≤
      Fintype.card (Fin (2*(16*d)) → Draw n B) := by
  let a := Advice.count (missed (B:=B) s)
  let T := B^n
  have bp : 0 < 256*g := by positivity
  have small : (256*g)^s.card * a^4 ≤ T^4 := one_miss s pos bp size
  have hi : (n^s.card)^4 * (2^(2*(16*d))*a^(16*d)) ≤ T^(16*d) := by
    have eq : 2^(2*(16*d)) = 256^(4*d) := by
      rw [show 256 = (2:ℕ)^8 by decide,← pow_mul]
      ring
    have sub : 256^(4*d) ≤ (256^s.card)^(4*d) :=
      Nat.pow_le_pow_left (Nat.le_self_pow (card_pos.mpr ne).ne' _) _
    rw [eq]
    refine (Nat.mul_le_mul (Nat.pow_le_pow_left (Nat.pow_le_pow_left fit _) _)
      (Nat.mul_le_mul_right _ sub)).trans ?_
    calc
      _ = ((256*g)^s.card * a^4)^(4*d) := by
        rw [mul_pow _ (a^4),mul_pow 256,mul_pow (256^s.card)]
        repeat rw [← pow_mul]
        ring
      _ ≤ (T^4)^(4*d) := Nat.pow_le_pow_left small _
      _ = _ := by rw [← pow_mul]; ring
  refine (Nat.mul_le_mul_left _ (many_bad (missed (B:=B) s) (16*d))).trans ?_
  rw [show Fintype.card (Fin (2*(16*d)) → Draw n B) = T^(16*d) * T^(16*d) by
    rw [← pow_add,← two_mul]; simp [Draw,T],
    show Fintype.card (Draw n B) = T by simp [Draw,T],
    ← mul_assoc (2^_),← mul_assoc]
  exact Nat.mul_le_mul_right (T^(16*d)) hi

end Knowing.Encoder
