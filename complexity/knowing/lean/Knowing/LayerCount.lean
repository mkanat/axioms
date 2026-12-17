import Knowing.RetentionBudget

/-! # Counting slot labels and the two contributions to failure -/

noncomputable section
namespace Knowing.RetainedClique
open Finset Knowing.CliqueBits Knowing.CircuitBanks
open scoped Classical

variable {d m r K : ℕ}

theorem position_bound (start : 64 ≤ d) : 4*d^3 ≤ 2^(2*d) := by
  obtain ⟨k,rfl⟩ := Nat.exists_eq_add_of_le start
  clear start
  induction k with
  | zero => decide
  | succ k h =>
    rw [show 2*(64+k.succ) = 2*(64+k)+2 by omega,pow_add]
    refine le_trans ?_ (Nat.mul_le_mul_right _ h)
    ring_nf
    omega

theorem scale (start : 64 ≤ d) (small : m ≤ 4*d^3)
    (size : K ≤ 2^(d^2)) : (2^(2*d)+m)*K ≤ 2^((d+1)^2) := by
  calc
    _ ≤ (2^(2*d)+2^(2*d))*2^(d^2) := Nat.mul_le_mul
      (Nat.add_le_add_left (small.trans (position_bound start)) _) size
    _ = _ := by rw [← mul_two,← pow_succ,← pow_add]; congr 1; ring

theorem offers (start : 64 ≤ d) (small : m ≤ 4*d^3) (prime : r ≤ 2*m)
    (size : K ≤ 2^(d^2)) :
    2^((d^3)+1) * ((m+1)*K*2^d*r) ≤ 2^(2*d^3) := by
  have each : m ≤ 2^(2*d) := small.trans (position_bound start)
  have first : m+1 ≤ 2^(2*d+1) := by
    rw [pow_succ]
    have : 0 < 2^(2*d) := by positivity
    omega
  have next : r ≤ 2^(2*d+1) := by rw [pow_succ]; omega
  calc
    _ ≤ 2^(d^3+1) * (2^(2*d+1) * 2^(d^2) * 2^d * 2^(2*d+1)) := by gcongr
    _ ≤ _ := by
      simp only [← pow_add]
      apply Nat.pow_le_pow_right (by decide)
      obtain ⟨j,rfl⟩ := Nat.exists_eq_add_of_le start
      ring_nf
      omega

theorem double_loss (start : 64 ≤ d) :
    2^(d^3+1) * (2^(2*d))^4 ≤ (2^((d-1)^3))^2 := by
  rw [← pow_mul,← pow_add,← pow_mul]
  apply Nat.pow_le_pow_right (by decide)
  have := failure_exponent start
  omega

end Knowing.RetainedClique
