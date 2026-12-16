import Knowing.OracleTrade

/-! # Bounding the loss using the square root of log N times log log N -/

noncomputable section
namespace Knowing.Packing.Smaller
open Finset
open scoped Classical

variable {m j L D N : ℕ}

def weight (N : ℕ) := digits (digits N) + 20
def overhead (N : ℕ) := 64 * Nat.sqrt (digits N * weight N)

theorem scale_interval (pos : 0 < j) (large : 868*j ≤ L) :
    ∃ m, 6 ≤ m ∧ (24*m^2+4)*j ≤ L ∧ L < (24*(m+1)^2+4)*j := by
  let m := Nat.sqrt ((L/j-4)/24)
  have small : 868 ≤ L/j := (Nat.le_div_iff_mul_le pos).mpr large
  have bound : m^2 ≤ (L/j-4)/24 := Nat.sqrt_le' _
  have more : (L/j-4)/24 < (m+1)^2 := Nat.lt_succ_sqrt' _
  rw [Nat.le_div_iff_mul_le (by decide)] at bound
  rw [Nat.div_lt_iff_lt_mul (by decide)] at more
  have six : 6 ≤ m := by
    by_contra! less
    have := Nat.pow_le_pow_left (by omega : m+1 ≤ 6) 2
    omega
  refine ⟨m,six,(Nat.le_div_iff_mul_le pos).mp ?_,(Nat.div_lt_iff_lt_mul pos).mp ?_⟩ <;> omega

theorem low_root (two : 2 ≤ D) (high : 20 ≤ j) (small : D ≤ 870*j) :
    2*D ≤ 64 * Nat.sqrt (D*j) := by
  have b : (D+32)^2 ≤ 32^2*(D*j) := by
    nlinarith only [two,Nat.mul_le_mul_left D high,Nat.mul_le_mul_left D small]
  have s := Nat.lt_succ_sqrt' (D*j)
  have h : D+32 < 32*(Nat.sqrt (D*j)+1) := by
    by_contra! le
    have h := Nat.pow_le_pow_left le 2
    rw [mul_pow] at h
    exact s.not_ge (Nat.le_of_mul_le_mul_left (h.trans b) (by decide))
  omega

theorem high_root {t : ℕ} (six : 6 ≤ t) (fit : 24*t^2 ≤ D*j) :
    300*t ≤ 64 * Nat.sqrt (D*j) := by
  have b : (300*t+64)^2 ≤ 64^2*(D*j) := by
    nlinarith only [six,fit,Nat.mul_le_mul_left t six]
  have s := Nat.lt_succ_sqrt' (D*j)
  have h : 300*t+64 < 64*(Nat.sqrt (D*j)+1) := by
    by_contra! le
    have h := Nat.pow_le_pow_left le 2
    rw [mul_pow] at h
    exact s.not_ge (Nat.le_of_mul_le_mul_left (h.trans b) (by decide))
  omega

theorem scale_for (N : ℕ) :
    N^2 ≤ 2^overhead N ∨
    ∃ m, 6 ≤ m ∧ Window (2^weight N) (weight N) (16*m^2) ∧
      (2^weight N)^(24*m^2+4) ≤ N ∧ N ≤ (2^weight N)^(24*(m+1)^2+4) ∧
      (2^weight N)^(300*m) ≤ 2^overhead N := by
  let j := weight N
  have high : 20 ≤ j := Nat.le_add_left ..
  by_cases big : 868*j ≤ Nat.log 2 N
  · right
    obtain ⟨m,six,a,b⟩ := scale_interval (by omega) big
    have nz : N ≠ 0 := by
      intro eq
      rw [eq,Nat.log_zero_right] at big
      omega
    have l : 16 ≤ 16*m^2 := by nlinarith
    have le : j*(16*m^2+1)+2 ≤ digits N := by
      unfold digits
      rw [mul_comm _ j] at a
      exact Nat.add_le_add_right ((Nat.mul_le_mul_left j (by omega : 16*m^2+1 ≤ 24*m^2+4)).trans a) _
    have room : 2^20*(j*(16*m^2+1)+2) ≤ 2^j := by
      apply (Nat.mul_le_mul_left (2^20) (le.trans (digits_limit _).le)).trans
      rw [← pow_add,add_comm]
      exact le_rfl
    refine ⟨m,six,⟨rfl,by omega,l,room⟩,?_,?_,?_⟩
    · rw [← pow_mul,mul_comm]
      exact (Nat.pow_le_pow_right (by decide) a).trans (Nat.pow_log_le_self 2 nz)
    · rw [← pow_mul,mul_comm]
      exact (Nat.lt_pow_succ_log_self (by decide) N).le.trans (Nat.pow_le_pow_right (by decide) b)
    have fit : 24*(m*j)^2 ≤ digits N*j := by
      have low : (24*m^2)*j ≤ digits N := by unfold digits; rw [add_mul] at a; omega
      exact le_trans (by ring_nf; exact le_rfl) (Nat.mul_le_mul_right j low)
    have z := high_root (six.trans (Nat.le_mul_of_pos_right m (by omega : 0 < j))) fit
    rw [← pow_mul]
    exact Nat.pow_le_pow_right (by decide) (by unfold overhead; change j*(300*m) ≤ 64*Nat.sqrt (digits N*j); linarith)
  left
  apply (Nat.pow_le_pow_left (digits_limit N).le 2).trans
  rw [← pow_mul,mul_comm]
  exact Nat.pow_le_pow_right (by decide) (low_root (digits_pos N) high (by unfold digits; omega))


/-- Every input size, with no asymptotic proviso. The logarithms are
rounded down and increased by two, including at zero. -/
theorem oracle_price {n s : ℕ} {p q : ℝ}
    (gap : 1/4 < p-q) (solve : solvesWith N ((N+1)/2) n s p q) :
    N^2 ≤ 2^overhead N * (n^2 * digits s + (digits s)^3) := by
  rcases scale_for N with small|⟨m,six,g,le,top,r⟩
  · have pos := digits_pos s
    exact small.trans (Nat.le_mul_of_pos_right _ (by positivity))
  exact (uniform_band six g le top gap solve).trans (Nat.mul_le_mul_right _ r)

theorem exact_price {n s : ℕ} (solve : exactWith N ((N+1)/2) n s) :
    N^2 ≤ 2^overhead N * (n^2 * digits s + (digits s)^3) :=
  oracle_price (by norm_num) solve.random

end Knowing.Packing.Smaller
