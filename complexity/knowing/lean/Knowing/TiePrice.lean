import Knowing.PairShifts

/-! # The deduction per tied pair and the exact initial 28-vertex budget -/

noncomputable section
namespace Knowing.Unnamed
open Finset
open scoped Classical

open GraphCode.Parity
variable {V I : Type} [Fintype V] [Fintype I] {U : V → I → F}

theorem Clean.local_fee (h : Clean U) (g : WalkGram U) (pending : 0 < (tied U).card) :
    2^Fintype.card V * (∑ x ∈ fiber U 0, hits U x) ≤
    (fiber U 0).card * (2 * 4^Fintype.card I * (tied U).card) := by
  refine (Nat.mul_le_mul_left _ g.hits_bound).trans ?_
  rw [← h.count 0,show 4 = 2^2 from rfl,← pow_mul,mul_comm 2 (Fintype.card I),pow_mul,sq]
  have bound : (tied U).card + 1 ≤ 2 * (tied U).card := by omega
  refine (Nat.mul_le_mul_left _ (Nat.mul_le_mul_left _ bound)).trans_eq ?_
  ring

theorem Clean.active_step (h : Clean U) (g : WalkGram U) (pending : 0 < (tied U).card)
    (q : ℕ) :
    (fiber U 0).card * (2^Fintype.card V -
      (q + 2*4^Fintype.card I) * (tied U).card) ≤
    ∑ x ∈ fiber U 0, (2^Fintype.card V - fee U x q 0) := by
  refine le_trans ?_ (clamp_split (fiber U 0) (fun _ => 2^Fintype.card V)
    (fun x => fee U x q 0))
  simp only [fee,sum_const,nsmul_eq_mul,Nat.cast_id,sum_add_distrib,add_zero,← mul_sum,
    Nat.mul_sub,add_mul,Nat.mul_add]
  apply Nat.sub_le_sub_left
  apply add_le_add _ (h.local_fee g pending)
  rw [mul_comm 2 q,mul_assoc q 2,h.tie_total,mul_left_comm q]

/-- The step cost in multiples of the reciprocal of 2^n.
The first term is the allowed probability of retaining a tie. -/
def tiePrice (shift k j : ℕ) : ℕ :=
  2^(shift+j) + 2^(j+1)*(2^k - 2^j)

theorem price_last (s k : ℕ) : tiePrice s k k = 2^(s+k) := by simp [tiePrice]

theorem price_step (s k j : ℕ) (early : j < k) :
    2 * tiePrice s k j = tiePrice s k (j+1) + 2 * (2 * 4^j) := by
  have bound : 2^(j+1) ≤ 2^k := Nat.pow_le_pow_right (by decide) early
  have part : 2^k - 2^j = (2^k - 2^(j+1)) + 2^j := by rw [pow_succ] at *; omega
  unfold tiePrice
  rw [part, ← add_assoc s, pow_succ (2:ℕ) (s+j),pow_succ (2:ℕ) (j+1),
    show (4:ℕ) = 2^2 from rfl,← pow_mul,mul_comm 2 j,pow_mul,sq,pow_succ]
  ring

theorem fits_twenty_eight :
    2^280 * Nat.factorial 28 * 2^28 <
    2^378 * (2^28 - 378 * tiePrice 13 11 1) := by
  decide +kernel

end Knowing.Unnamed
