import Knowing.TieReserve
import Knowing.TieCount

/-! # Affine probabilities for the two reserves at a split -/

noncomputable section
namespace Knowing.Unnamed
open Finset
open scoped Classical

open GraphCode.Parity
namespace SwapCode

variable {V I J : Type} [Fintype V] [Fintype I] [Fintype J]

def combined (U : V → I → F) (D : V → J → F) (v : V) := Sum.elim (U v) (D v)
def survive (U : V → I → F) (D : V → J → F) (b : I → F) :=
  fiber U b ∩ fiber D 0
def risk (U : V → I → F) (D : V → J → F) (b : I → F) :=
  (survive U D b).filter fun x => ∃ c, predict (combined U D) c = x

variable {U : V → I → F} {D : V → J → F}

theorem combined_count (b : I → F)
    (hu : ∀ c, predict U c = 0 → c = 0)
    (hd : ∀ c, predict (combined U D) c = 0 → c = 0) :
    2^Fintype.card J * (survive U D b).card = (fiber U b).card := by
  have h : survive U D b = fiber (combined U D) (Sum.elim b 0) := by
    ext x
    simp [survive,fiber,funext_iff,Sum.forall,evaluate,combined]
  apply Nat.eq_of_mul_eq_mul_left (show 0 < 2^Fintype.card I by positivity)
  rw [←mul_assoc,←pow_add,← Fintype.card_sum,h,count_of_full hd,count_of_full hu]

theorem risk_count (U : V → I → F) (D : V → J → F) (b : I → F) :
    (risk U D b).card ≤ 2^(Fintype.card I + Fintype.card J) := by
  have incl : risk U D b ⊆ univ.image (predict (combined U D)) := by
    intro x hx
    obtain ⟨c,hc⟩ := (mem_filter.mp hx).2
    exact mem_image.mpr ⟨c,mem_univ _,hc⟩
  exact (card_le_card incl).trans (card_image_le.trans (by
    simp [F,ZMod.card]))

theorem pay_counts (k : ℕ) (b : I → F) (early : Fintype.card I < k)
    (small : Fintype.card J ≤ 3) (hu : ∀ c, predict U c = 0 → c = 0)
    (hd : ∀ c, predict (combined U D) c = 0 → c = 0) :
    let n := Fintype.card V
    let j := Fintype.card I
    let t := Fintype.card J
    ((survive U D b).card : ℝ) / (fiber U b).card * reserve n k (j+1) t +
      ((risk U D b).card : ℝ) / (fiber U b).card * reserve n k (j+1) (t-1) ≤
      reserve n k j t := by
  have pos : (0:ℝ) < (fiber U b).card := by
    have hp : 0 < 2 ^ Fintype.card I * (fiber U b).card := by rw [count_of_full hu]; positivity
    exact_mod_cast Nat.pos_of_mul_pos_left hp
  apply pay_step _ _ _ _ early small
  · rw [div_le_div_iff₀ pos (by positivity),one_mul,mul_comm]
    exact_mod_cast (combined_count (D:=D) b hu hd).le
  · rw [div_le_div_iff₀ pos (by positivity)]
    have h := Nat.mul_le_mul_right (2^Fintype.card V) (risk_count U D b)
    have eq : 2^(Fintype.card I + Fintype.card J)*2^Fintype.card V =
        2^(2*Fintype.card I + Fintype.card J)*(fiber U b).card := by
      rw [← count_of_full hu b,← mul_assoc,←pow_add]
      congr 2
      omega
    exact_mod_cast h.trans_eq eq

end SwapCode

end Knowing.Unnamed
