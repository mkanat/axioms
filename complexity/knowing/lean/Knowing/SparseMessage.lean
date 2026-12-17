import Knowing.ParityPruning
import Mathlib.Data.Fintype.Pigeonhole

/-! # Equal responses on a small set of gates -/

noncomputable section
namespace Knowing.Encoder
open Finset
open scoped Classical

open Blocks Hash SparseParity

variable {n s L : ℕ}

/-- The address deletion argument with an arbitrary target population. -/
theorem save_rows (v : Board n) (p : Pool n) {h t B w : ℕ}
    (pos : 0 < t) (b : 0 < B) (size : h ≤ t)
    (few : p.2.card ≤ t * B) (many : w * B^h ≤ p.1.card)
    (sparse : ∀ i ∈ p.1, (v i ∩ p.2).card ≤ h) :
    Keeps v p (thin v p t) ∧ (thin v p t).2.card ≤ 2*t ∧ w ≤ (thin v p t).1.card := by
  unfold thin
  obtain ⟨kept,card⟩ := keeps v p (p.2.card-2*t)
  refine ⟨kept,by omega,?_⟩
  by_cases le : p.2.card ≤ 2*t
  · rw [Nat.sub_eq_zero_of_le le,repeatPrune]
    exact (Nat.le_mul_of_pos_right w (pow_pos b h)).trans many
  have start : w*p.2.card.descFactorial h ≤ p.1.card*t^h := by
    calc
      _ ≤ w*(t*B)^h := Nat.mul_le_mul_left _ <|
        (Nat.descFactorial_le_pow ..).trans (Nat.pow_le_pow_left few _)
      _ = w*B^h*t^h := by rw [mul_pow]; ring
      _ ≤ _ := Nat.mul_le_mul_right _ many
  apply Nat.le_of_mul_le_mul_right _ (pow_pos pos h)
  refine le_trans (Nat.mul_le_mul_left _ ?_)
    (saves v p sparse start (p.2.card-2*t) (Nat.sub_le ..))
  exact le_trans (Nat.pow_le_pow_left (by omega) _) (Nat.pow_sub_le_descFactorial ..)

/-- A sparse message can carry more than four bits per unit of s L. -/
theorem spare_messages (hl : 0 < L) (hs : 0 < s) (small : s ≤ 2^L)
    (many : 2^(6*L) ≤ n) : 2^(4*(s*L)) < n.choose s := by
  have t : s * 2^(4*L) ≤ 2^(5*L) := by
    refine (Nat.mul_le_mul_right _ small).trans ?_
    rw [← pow_add,show L+4*L = 5*L by omega]
  have u := small.trans (Nat.pow_le_pow_right (by decide : 0 < 2) (show L ≤ 5*L by omega))
  have v : 2 * 2^(5*L) ≤ n := by
    rw [mul_comm,← pow_succ]
    exact (Nat.pow_le_pow_right (by decide) (by omega : 5*L+1 ≤ 6*L)).trans many
  apply Nat.lt_of_mul_lt_mul_left (a:=s^s)
  calc
    _ = (s * 2^(4*L))^s := by rw [mul_pow,← pow_mul,show 4*(s*L) = 4*L*s by ring]
    _ < (n+1-s)^s := Nat.pow_lt_pow_left (by omega) hs.ne'
    _ ≤ n.descFactorial s := Nat.pow_sub_le_descFactorial ..
    _ ≤ _ := by
      rw [Nat.descFactorial_eq_factorial_mul_choose]
      exact Nat.mul_le_mul_right _ (Nat.factorial_le_pow _)

theorem many_messages (hl : 0 < L) (hs : 0 < s) (small : s ≤ 2^L)
    (many : 2^(6*L) ≤ n) : 2^(3*(s*L)) < n.choose s :=
  (Nat.pow_le_pow_right (by decide) (by omega : 3*(s*L) ≤ 4*(s*L))).trans_lt
    (spare_messages hl hs small many)

theorem collision (M : Bits n → Word → Bool) (R : Bits n) (C : Finset Word)
    (hl : 0 < L) (hs : 0 < s) (small : s ≤ 2^L)
    (many : 2^(6*L) ≤ R.card) (few : C.card ≤ 3*(s*L)) :
    ∃ S T : Bits n, S ⊆ R ∧ T ⊆ R ∧ S.card = s ∧ T.card = s ∧ S ≠ T ∧
      ∀ a ∈ C, M S a = M T a := by
  let f : ↥(R.powersetCard s) → (↥C → Bool) := fun H a => M H.val a.val
  have bound : Fintype.card (↥C → Bool) < Fintype.card ↥(R.powersetCard s) := by
    rw [Fintype.card_fun,Fintype.card_bool,Fintype.card_coe,Fintype.card_coe,card_powersetCard]
    exact (Nat.pow_le_pow_right (by decide) few).trans_lt (many_messages hl hs small many)
  obtain ⟨S,T,ne,e⟩ := Fintype.exists_ne_map_eq_of_card_lt f bound
  obtain ⟨sub,sz⟩ := mem_powersetCard.mp S.property
  obtain ⟨sub',sz'⟩ := mem_powersetCard.mp T.property
  exact ⟨S.val,T.val,sub,sub',sz,sz',fun h => ne (Subtype.ext h),
    fun a ha => congrFun e ⟨a,ha⟩⟩

end Knowing.Encoder
