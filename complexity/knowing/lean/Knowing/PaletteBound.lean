import Knowing.PaletteCharge

/-! # The discarded part of the message interval is exponentially small -/

noncomputable section
namespace Knowing.GraphCode
open Finset
open scoped Classical

namespace Palette

theorem empty_subset {q i : ℕ} (hi : i ≤ q) :
    q^i * (q-i) ≤ q * (q-1)^i := by
  induction i with
  | zero => simp
  | succ i ih =>
    have h : q * (q-(i+1)) ≤ (q-i)*(q-1) := by
      generalize hx : q-(i+1) = x
      generalize hy : q-1 = y
      generalize hz : q-i = z
      have hq : q = y+1 := by omega
      have hi' : z = x+1 := by omega
      rw [hq,hi']
      nlinarith [show x ≤ y by omega]
    rw [pow_succ,pow_succ,mul_assoc,← mul_assoc q]
    exact le_trans (Nat.mul_le_mul_left _ h) (by
      rw [← mul_assoc]
      exact Nat.mul_le_mul_right _ (ih (by omega)))

theorem term {q i : ℕ} (n : ℕ) (hi : i ≤ q) :
    (q.choose i * 7^i * (q-i)^n) * (q^n)^q ≤
      q^n * ((7 * (q-1)^n)^i * (q^n)^(q-i) * q.choose i) := by
  have h := Nat.pow_le_pow_left (empty_subset hi) n
  rw [mul_pow,mul_pow,← pow_mul,← pow_mul,mul_comm i,pow_mul,pow_mul] at h
  calc
    _ = q.choose i * 7^i * ((q^n)^i * (q-i)^n) * (q^n)^(q-i) := by
      conv_lhs =>
        arg 2
        rw [← Nat.add_sub_of_le hi, pow_add,Nat.add_sub_of_le hi]
      ring
    _ ≤ q.choose i * 7^i * (q^n * ((q-1)^n)^i) * (q^n)^(q-i) := by gcongr
    _ = _ := by ring

theorem charge_mul (q n : ℕ) :
    charge q n * (q^n)^q ≤ q^n * (7*(q-1)^n + q^n)^q := by
  unfold charge
  rw [sum_mul,add_pow, mul_sum]
  exact sum_le_sum fun i hi => by
    simp only [Nat.cast_id]
    exact term n (Nat.le_of_lt_succ (mem_range.mp hi))

theorem one_letter_aux {q : ℕ} (hq : 0 < q) (i : ℕ) :
    (q-1)^i * (q+i) ≤ q^i*q := by
  induction i with
  | zero => simp
  | succ i ih =>
    have h : (q-1)*(q+(i+1)) ≤ (q+i)*q := by
      generalize hx : q-1 = x
      rw [show q = x+1 by omega]
      nlinarith
    rw [pow_succ,mul_assoc,pow_succ]
    exact le_trans (Nat.mul_le_mul_left _ h) (by
      rw [← mul_assoc]
      exact Nat.mul_le_mul_right _ ih)

theorem one_letter {q n : ℕ} (hq : 0 < q) (hn : 5*q ≤ n) :
    32 * (q-1)^n ≤ q^n := by
  have one : 2 * (q-1)^q ≤ q^q := by
    apply Nat.le_of_mul_le_mul_right _ hq
    convert one_letter_aux hq q using 1
    ring
  have many := Nat.pow_le_pow_left one 5
  rw [mul_pow,← pow_mul,← pow_mul,mul_comm q] at many
  obtain ⟨j,rfl⟩ := Nat.exists_eq_add_of_le hn
  rw [pow_add,pow_add,← mul_assoc]
  exact Nat.mul_le_mul many (Nat.pow_le_pow_left (by omega) _)

theorem near_full {q n : ℕ} (hq : 0 < q) (hn : 5*q ≤ n) :
    charge q n ^ 2 ≤ 2^q * (q^n)^2 := by
  have h : (7*(q-1)^n + q^n)^2 ≤ 2 * (q^n)^2 := by
    generalize hx : (q-1)^n = x
    generalize hy : q^n = y
    have h' := one_letter hq hn
    rw [hx,hy] at h'
    nlinarith
  have t := Nat.pow_le_pow_left (charge_mul q n) 2
  have swap (x : ℕ) : (x^q)^2 = (x^2)^q := by rw [← pow_mul,← pow_mul,mul_comm q]
  rw [mul_pow,mul_pow,swap,swap] at t
  apply Nat.le_of_mul_le_mul_right _ (show 0 < ((q^n)^2)^q by positivity)
  refine t.trans ((Nat.mul_le_mul_left _ (Nat.pow_le_pow_left h q)).trans ?_)
  rw [mul_pow]
  exact le_of_eq (by ring)

theorem small_loss {q n a : ℕ} (hq : 0 < q) (hn : 5*q ≤ n) (ha : q ≤ 3*a) :
    2^q * charge q n ^ 2 ≤ (8^a * q^n)^2 := by
  refine (Nat.mul_le_mul_left _ (near_full hq hn)).trans ?_
  rw [mul_pow,← mul_assoc,← mul_pow]
  apply Nat.mul_le_mul_right
  rw [show 8^a = 2^(3*a) by rw [pow_mul]; norm_num, mul_comm, ← pow_mul,
      mul_comm (3*a) 2, pow_mul]
  exact Nat.pow_le_pow_right (by decide) ha

end Palette

end Knowing.GraphCode
