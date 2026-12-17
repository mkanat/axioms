import Knowing.RangeDetectors

/-! # Avoiding all support and row failures at once -/

noncomputable section
namespace Knowing.Encoder
open Finset
open scoped Classical

open Hash
variable {n : ℕ} {I : Type} [Fintype I]

theorem avoid_masks (P : Bits n → I → Prop) (large : 2 ≤ n)
    (few : ∀ S : Bits n, S.Nonempty →
      (n^S.card)^4 * Advice.count (P S) ≤ Fintype.card I) :
    n^2 * Advice.count (fun x => ∃ S : Bits n, S.Nonempty ∧ P S x) ≤ Fintype.card I := by
  let U := fun j => (univ : Bits n).powersetCard (j+1)
  let H := fun j (x : I) => ∃ S ∈ U j, P S x
  have per (j : ℕ) : n^3 * Advice.count (H j) ≤ Fintype.card I := by
    have size : (U j).card ≤ n^(j+1) := by
      simp only [U,card_powersetCard,card_univ,Fintype.card_fin]
      exact Nat.choose_le_pow _ _
    have one (S) (m : S ∈ U j) : (n^(j+1))^4 * Advice.count (P S) ≤ Fintype.card I := by
      have eq := (mem_powersetCard.mp m).2
      rw [← eq]
      exact few S (card_pos.mp (by omega))
    have pos : 0 < n := by omega
    apply Nat.le_of_mul_le_mul_left _ (by positivity : 0 < n^(j+1))
    rw [← mul_assoc]
    have many : n^(j+1) * n^3 ≤ (n^(j+1))^4 := by
      rw [← pow_add,← pow_mul]
      exact Nat.pow_le_pow_right pos (by omega)
    refine (Nat.mul_le_mul many (Advice.count_sum (U j) P)).trans ?_
    rw [mul_sum]
    exact (sum_le_sum one).trans (by rw [sum_const,smul_eq_mul]; exact Nat.mul_le_mul_right _ size)
  have cover : Advice.count (fun x => ∃ S : Bits n, S.Nonempty ∧ P S x) ≤
      ∑ j ∈ range n, Advice.count (H j) := by
    refine (Advice.count_mono (Q:=fun x => ∃ j ∈ range n, H j x) ?_).trans
      (Advice.count_sum _ H)
    rintro x ⟨S,h,ok⟩
    have gt := card_pos.mpr h
    have le : S.card ≤ n := by simpa using card_le_univ S
    exact ⟨S.card-1,mem_range.mpr (by omega),S,
      mem_powersetCard.mpr ⟨subset_univ _,by omega⟩,ok⟩
  apply Nat.le_of_mul_le_mul_left _ (by omega : 0 < n)
  rw [← mul_assoc,← pow_succ']
  refine (Nat.mul_le_mul_left _ cover).trans ?_
  rw [mul_sum]
  exact (sum_le_sum (fun j _ => per j)).trans_eq (by rw [sum_const,card_range,smul_eq_mul])

theorem select_detector [Nonempty I] (P : Bits n → I → Prop) (Q : Fin n → I → Prop)
    (large : 2 ≤ n) (few : ∀ S : Bits n, S.Nonempty →
      (n^S.card)^4 * Advice.count (P S) ≤ Fintype.card I)
    (sparse : ∀ i, n^3 * Advice.count (Q i) ≤ Fintype.card I) :
    ∃ x, (∀ S : Bits n, S.Nonempty → ¬P S x) ∧ (∀ i, ¬Q i x) := by
  let A := univ.filter fun x => ∃ S : Bits n, S.Nonempty ∧ P S x
  let B := univ.filter fun x => ∃ i, Q i x
  have a : n^2*A.card ≤ Fintype.card I := by
    simpa only [Advice.count_card] using avoid_masks P large few
  have b : n^2*B.card ≤ Fintype.card I := by
    apply Nat.le_of_mul_le_mul_left _ (by omega : 0 < n)
    rw [← mul_assoc,← pow_succ']
    have h : B.card ≤ ∑ i, Advice.count (Q i) := by
      simpa only [Advice.count_card] using Advice.count_union (fun x i => Q i x)
    refine (Nat.mul_le_mul_left _ h).trans ?_
    rw [mul_sum]
    exact (sum_le_sum (s:=univ) (fun i _ => sparse i)).trans_eq
      (by rw [sum_const,smul_eq_mul,card_univ,Fintype.card_fin])
  have pos : 0 < Fintype.card I := Fintype.card_pos
  have size : (A ∪ B).card < (univ : Finset I).card := by
    rw [card_univ]
    refine (card_union_le ..).trans_lt ?_
    apply Nat.lt_of_mul_lt_mul_left (a:=n^2)
    rw [mul_add]
    exact (Nat.add_le_add a b).trans_lt (by nlinarith [show 2 < n^2 by nlinarith])
  obtain ⟨x,_,h⟩ := exists_mem_notMem_of_card_lt_card size
  exact ⟨x,fun S hs e => h (mem_union.mpr (.inl (mem_filter.mpr ⟨mem_univ _,S,hs,e⟩))),
    fun i e => h (mem_union.mpr (.inr (mem_filter.mpr ⟨mem_univ _,i,e⟩)))⟩

end Knowing.Encoder
