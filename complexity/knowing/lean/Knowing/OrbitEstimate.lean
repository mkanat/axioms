import Knowing.MoveClasses

/-! # An explicit Burnside bound with an elementary support count -/

noncomputable section
namespace Knowing.Unnamed
open Finset
open scoped Classical

open Equiv MulAction

variable (V : Type) [Fintype V]

theorem orbits :
    Fintype.card (Shape V) * (Fintype.card V).factorial =
    ∑ a ∈ range (Fintype.card V+1), mass V a := by
  have h := sum_card_fixedBy_eq_card_orbits_mul_card_group (Perm V) (Graph V)
  rw [Fintype.card_perm] at h
  have maps : Set.MapsTo (fun p : Perm V => (moved p).card)
      ↑(univ : Finset (Perm V)) ↑(range (Fintype.card V+1)) := fun p _ =>
    mem_range.mpr (Nat.lt_succ_of_le (card_le_univ _))
  rw [← h, ← sum_fiberwise_of_maps_to maps]
  rfl

theorem lower_bound :
    2^((Fintype.card V).choose 2) ≤ Fintype.card (Shape V) * (Fintype.card V).factorial := by
  rw [orbits, ← total]
  have h : Fintype.card (Graph V) ≤ mass V 0 := by
    have mem : (1 : Perm V) ∈ batch V 0 := by simp [batch,moved]
    have h := single_le_sum (s := batch V 0) (f := fun p =>
      Fintype.card (fixedBy (Graph V) p)) (fun _ _ => Nat.zero_le _) mem
    let f : Graph V → fixedBy (Graph V) (1 : Perm V) := fun g =>
      ⟨g,mem_fixedBy.mpr (one_smul _ _)⟩
    exact (Fintype.card_le_of_injective f (fun _ _ hh => congrArg Subtype.val hh)).trans h
  exact h.trans (single_le_sum (f:=mass V) (fun _ _ => Nat.zero_le _)
    (mem_range.mpr (Nat.succ_pos _)))

theorem all_others {b Q : ℕ} (room : 4*b+2 ≤ Fintype.card V)
    (small : 1 ≤ Q) (fits : Q*Fintype.card V^2 ≤ 2^b) (a : ℕ) :
    Q * mass V (a+1) ≤ Fintype.card (Graph V) := by
  have v := one_batch V (a+1) b room
  have h := Nat.mul_le_mul_left (mass V (a+1)) (Nat.pow_le_pow_left fits (a+1))
  rw [mul_pow] at h
  have low : Q ≤ Q^(a+1) := by
    simpa using Nat.pow_le_pow_right small (Nat.le_add_left 1 a)
  apply Nat.le_of_mul_le_mul_left _ (show 0 < (Fintype.card V^2)^(a+1) by
    have : 0 < Fintype.card V := by omega
    positivity)
  nlinarith only [h,v,Nat.mul_le_mul_right ((Fintype.card V^2)^(a+1)*mass V (a+1)) low]

theorem upper_bound {b Q : ℕ} (room : 4*b+2 ≤ Fintype.card V)
    (small : 1 ≤ Q) (fits : Q*Fintype.card V^2 ≤ 2^b) :
    Q * (Fintype.card (Shape V) * (Fintype.card V).factorial) ≤
      (Q + Fintype.card V) * 2^((Fintype.card V).choose 2) := by
  rw [orbits,sum_range_succ',←total]
  have base : mass V 0 ≤ Fintype.card (Graph V) := by simpa using one_batch V 0 b room
  have tail := sum_le_sum (s := range (Fintype.card V))
    (fun a _ => all_others V room small fits a)
  rw [← mul_sum,sum_const,card_range,Nat.nsmul_eq_mul] at tail
  linarith only [tail,Nat.mul_le_mul_left Q base]

end Knowing.Unnamed
