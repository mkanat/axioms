import Knowing.SupportSplit

/-! # A path estimate with a free numerical scale for counting classifications -/

noncomputable section
namespace Knowing.Capacity
open Finset
open scoped Classical

variable {I A : Type} [Fintype I]

def leaves : ℕ → ℕ → ℕ
  | 0,_ => 1
  | _+1,0 => 1
  | q+1,k+1 => leaves q (k+1) + leaves q k

def payment (X q k : ℕ) :=
  leaves q k + costs (fun h c => localCost X h (c+1)) q k

theorem payment_succ (X q k : ℕ) :
    payment X (q+1) (k+1) = localCost X (q+1) (k+1) +
      (payment X q (k+1) + payment X q k) := by
  unfold payment
  rw [leaves,costs]
  omega

def allowanceBits (X q k n : ℕ) := payment X q k + refund X q n

theorem outcomes {X k : ℕ} (pos : 0 < X) (q : ℕ)
    {M : I → Finset A} (size : ∀ i, (M i).card ≤ k) :
    (labels M q).card ≤ 2^allowanceBits X q k (Fintype.card I) := by
  induction q generalizing I k with
  | zero =>
    apply (two_outputs (.inl rfl)).trans
    exact Nat.le_self_pow (by simp [allowanceBits,payment,leaves]) _
  | succ q ih =>
    cases k with
    | zero =>
      apply (two_outputs (.inr fun i => card_eq_zero.mp (Nat.eq_zero_of_le_zero (size i)))).trans
      exact Nat.le_self_pow (by simp [allowanceBits,payment,leaves]) _
    | succ k =>
      let n := Fintype.card I
      let v := payment X q (k+1) + payment X q k
      let w := refund X (q+1) n - 2*chargeRows X (q+1) n
      have split (S) (m : S ∈ tests M) : (joined M q S).card ≤ 2^(v+w) := by
        let L := univ \ S
        obtain ⟨W,count,sub⟩ := lighter size q m
        have a := ih (M:=part M L) (fun i => size i.val)
        have b := (card_le_card sub).trans (ih count)
        have eq : Fintype.card ↥L + Fintype.card ↥S = n := by
          simp only [Fintype.card_coe,L,card_sdiff_of_subset (subset_univ S),card_univ]
          exact Nat.sub_add_cancel (card_le_univ _)
        have cost := add_refund pos eq q
        apply card_image_le.trans
        rw [card_product]
        apply (Nat.mul_le_mul a b).trans
        rw [← pow_add]
        apply Nat.pow_le_pow_right (by decide)
        unfold allowanceBits v w
        omega
      have overhead := add_refund pos (show n+0=n by omega) q
      apply (card_le_card (partition_outputs M q)).trans
      apply card_biUnion_le.trans
      apply (sum_le_sum split).trans
      rw [sum_const,smul_eq_mul]
      apply (Nat.mul_le_mul_right _ (local_tests size (Nat.succ_pos _) pos (q+1))).trans
      rw [← pow_add,allowanceBits,payment_succ]
      apply Nat.pow_le_pow_right (by decide)
      unfold v w
      unfold n at *
      omega

end Knowing.Capacity
