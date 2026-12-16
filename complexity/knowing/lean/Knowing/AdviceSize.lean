import Knowing.AdviceProfile

/-! # Explicit constants independent of the number of positions -/

noncomputable section
namespace Knowing.Advice
open Finset
open scoped Classical

def rows (h : ℕ) := 2 * lossFactor h * 2^h
def accuracy (h : ℕ) := 2 * lossFactor h * rows h
def cutoff (h : ℕ) := 16*(h+1)^2
def samples (h : ℕ) := 8*accuracy h*(target (h-1)*cutoff h)
def budget (h : ℕ) := samples h * h

private theorem twice_factor (h : ℕ) : 2 * lossFactor h = 2^(5*h+6) := by
  rw [lossFactor,show 32 = 2^5 by decide,← pow_mul,show 5*h+6 = 5*(h+1)+1 by ring,
      pow_succ']

theorem rows_eq (h : ℕ) : rows h = 2^(6*h+6) := by
  rw [rows,twice_factor,← pow_add]
  congr 1
  omega

theorem accuracy_eq (h : ℕ) : 8*accuracy h = 2^(11*h+15) := by
  rw [accuracy,twice_factor,rows_eq,show 8 = 2^3 by decide,← pow_add,← pow_add]
  congr 1
  omega

theorem accuracy_pos (h : ℕ) : 0 < accuracy h := by
  unfold accuracy rows lossFactor
  positivity

theorem samples_pos (h : ℕ) : 0 < samples h := by
  unfold samples cutoff
  have := accuracy_pos h
  have := target_pos (h-1)
  positivity

theorem samples_le (h : ℕ) : samples h ≤ 2^(14*h+19) := by
  have small : cutoff h ≤ 2^(4+2*h) := by
    rw [cutoff,pow_add,mul_comm 2 h,pow_mul]
    exact Nat.mul_le_mul_left (2^4) (Nat.pow_le_pow_left Nat.lt_two_pow_self _)
  unfold samples
  rw [accuracy_eq]
  have t : target (h-1) ≤ 2^h := (target_bound _).trans
    (Nat.pow_le_pow_right (by decide) (Nat.sub_le _ _))
  refine (Nat.mul_le_mul_left _ (Nat.mul_le_mul t small)).trans_eq ?_
  rw [← pow_add,← pow_add]
  congr 1
  omega

theorem budget_le (h : ℕ) : budget h ≤ 2^(15*h+19) := by
  refine (Nat.mul_le_mul (samples_le h) (Nat.lt_two_pow_self (n:=h)).le).trans_eq ?_
  rw [← pow_add]
  congr 1
  omega

theorem room (h : ℕ) : 8*accuracy h*(budget h + budget h+1)^h < 2^cutoff h := by
  have le : budget h + budget h+1 ≤ 2^(15*h+21) := by
    have bound := budget_le h
    have pos : 0 < 2^(15*h+19) := by positivity
    rw [show 15*h+21 = 15*h+19+2 by omega,pow_add,show 2^2 = 4 by decide]
    omega
  rw [accuracy_eq]
  refine lt_of_le_of_lt (Nat.mul_le_mul_left _ (Nat.pow_le_pow_left le _)) ?_
  rw [← pow_mul,← pow_add]
  apply (Nat.pow_lt_pow_iff_right (by decide : 1 < 2)).mpr
  unfold cutoff
  nlinarith

end Knowing.Advice
