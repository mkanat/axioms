import Knowing.FailedColumn

/-! # Nonnegative interval widths pay for both collisions and forbidden columns -/

noncomputable section
namespace Knowing.Unnamed
open Finset
open scoped Classical

open GraphCode.Parity

/-- Taking the positive part of a signed interval at a split is safe. -/
theorem clamp_split {A : Type} (s : Finset A) (income expense : A → ℕ) :
    (∑ a ∈ s, income a) - (∑ a ∈ s, expense a) ≤
      ∑ a ∈ s, (income a - expense a) := by
  rw [Nat.sub_le_iff_le_add,← sum_add_distrib]
  exact sum_le_sum fun i _ => by omega

theorem lost (s n j : ℕ) : (2^j * s) * 2^j * (n.choose 2 + 1) =
    s * ((n.choose 2 + 1) * 4^j) := by
  rw [show 4 = 2^2 from rfl,← pow_mul,Nat.mul_comm 2 j,pow_mul,sq]
  ring

variable {V I : Type} [Fintype V] [Fintype I]

def reserve (V I : Type) [Fintype V] [Fintype I] :=
  ((Fintype.card V).choose 2 + 1) * 4^Fintype.card I

variable {U : V → I → F}

theorem Clean.reserve_hits (h : Clean U) (b : I → F) :
    (∑ x ∈ fiber U b, 2^Fintype.card V * hits U x) ≤
      (fiber U b).card * reserve V I := by
  rw [← mul_sum]
  refine (Nat.mul_le_mul_left _ (sum_le_sum_of_subset (subset_univ _))).trans_eq ?_
  rw [all_hits,← mul_assoc,← h.count b]
  exact lost _ _ _

def fee (U : V → I → F) (x : V → F) (q future : ℕ) :=
  2*q * (tied (extend U x)).card + future + 2^Fintype.card V * hits U x

theorem Clean.column (h : Clean U) (b : I → F) (q future : ℕ) :
    (fiber U b).card * (2^Fintype.card V - (q * (tied U).card + future + reserve V I)) ≤
    ∑ x ∈ fiber U b, (2^Fintype.card V - fee U x q future) := by
  refine le_trans ?_ (clamp_split (fiber U b) (fun _ => 2^Fintype.card V)
    (fun x => fee U x q future))
  simp only [fee,sum_const,nsmul_eq_mul,Nat.cast_id,sum_add_distrib,← mul_sum,
    Nat.mul_sub,Nat.mul_add]
  apply Nat.sub_le_sub_left
  have r := h.reserve_hits b
  rw [← mul_sum] at r
  apply add_le_add _ r
  apply le_of_eq
  rw [mul_comm 2 q,mul_assoc q 2,h.tie_total]
  ring

theorem Clean.final_column (h : Clean U) (b : I → F) (q : ℕ) :
    (fiber U b).card * (2^Fintype.card V - q * (tied U).card) ≤
    ∑ x ∈ fiber U b, (2^Fintype.card V - 2*q * (tied (extend U x)).card) := by
  refine le_trans ?_ (clamp_split (fiber U b) (fun _ => 2^Fintype.card V)
    (fun x => 2*q * (tied (extend U x)).card))
  simp only [sum_const,nsmul_eq_mul,Nat.cast_id,← mul_sum,Nat.mul_sub]
  rw [mul_comm 2 q,mul_assoc q 2,h.tie_total,mul_left_comm q]

end Knowing.Unnamed
