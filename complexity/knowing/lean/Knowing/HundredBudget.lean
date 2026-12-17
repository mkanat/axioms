import Knowing.WalkTree

/-! # The sixteen-step labeled tree supplies the 939 bits needed before the free edges -/

noncomputable section
namespace Knowing.Unnamed
open Finset
open scoped Classical

open GraphCode.Parity

theorem loss_sum (n j k : ℕ) :
    3 * loss n j k + (n.choose 2 + 1)*4^j = (n.choose 2 + 1)*4^(j+k) := by
  induction k generalizing j with
  | zero => simp [loss]
  | succ k ih =>
    rw [loss,show j + (k+1) = j+1+k by omega,←ih (j+1),pow_succ]
    ring

abbrev initial : Hundred → Unit → F := fun _ _ => 1

theorem budget_numeral :
    2^939 * Nat.factorial 100 * 2^100 ≤
      product 100 1 16 * (2^100 - (2^84 * Nat.choose 100 2 + loss 100 1 15)) := by
  have fact : Nat.choose 100 2 = 4950 := by have := Nat.two_mul_choose_two 100; omega
  have z := loss_sum 100 1 15
  rw [fact] at z
  have calc_loss (x : ℕ) (bound : 3*x + (4950+1)*4^1 = (4950+1)*4^(1+15)) :
      x = 7088127687564 := by omega
  rw [fact,calc_loss _ z]
  decide +kernel

theorem enough_paths :
    2^939 * Nat.factorial 100 ≤ paths 16 initial := by
  have h := start_clean Hundred (by simp [Hundred])
  have t := h.tree 15 (2^84) (by simp [Hundred]) (by rw [Fintype.card_fin]; decide)
  rw [start_ties,Fintype.card_unit,Fintype.card_fin] at t
  exact Nat.le_of_mul_le_mul_right (budget_numeral.trans t) (by positivity)

theorem enough_with_edges :
    2^4425 * Nat.factorial 100 ≤ paths 16 initial * 2^(Nat.choose (100-16) 2) := by
  have free : Nat.choose (100-16) 2 = 3486 := by
    have := Nat.two_mul_choose_two 84
    change Nat.choose 84 2 = 3486
    omega
  rw [free,show (4425:ℕ) = 939+3486 from rfl,pow_add,mul_right_comm]
  exact Nat.mul_le_mul_right _ enough_paths

end Knowing.Unnamed
