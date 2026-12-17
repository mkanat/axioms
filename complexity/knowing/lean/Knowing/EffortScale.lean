import Knowing.TypicalSize

/-! # Choosing a single scale for the whole classification -/

noncomputable section
namespace Knowing.Capacity
open Finset
open scoped Classical

variable {q k x a : ℕ}

theorem bit_price (a x : ℕ) : 2^x * bits (a+1) ≤ 2^x*x+(a+1) := by
  by_cases e : bits (a+1) ≤ x
  · exact (Nat.mul_le_mul_left _ e).trans (Nat.le_add_right ..)
  let r := bits (a+1)-x-1
  have f : bits (a+1) = x+(r+1) := by unfold r; omega
  have cap : 2^(bits (a+1)-1) ≤ a+1 :=
    Nat.le_of_lt_succ (Nat.pow_pred_clog_lt_self 2 (by omega : 1 < a+1+1))
  rw [show bits (a+1)-1 = x+r by omega,pow_add] at cap
  rw [f,mul_add]
  exact Nat.add_le_add_left ((Nat.mul_le_mul_left _ (show r+1 ≤ 2^r from
    Nat.lt_pow_self (by decide))).trans cap) _

theorem price_scale (low : moment q k ≤ 2^(x+1) * layer q k) :
    effort q k ≤ (x+2)*layer q k := by
  have p := prices (fun i => bits (i+1)) q k
  rw [cost_eq] at p
  apply Nat.le_of_mul_le_mul_left _ (by positivity : 0 < 2^x)
  calc
    _ ≤ 2^x*(effort q k + bits (k+1)) := Nat.mul_le_mul_left _ (Nat.le_add_right ..)
    _ = 2^x*(∑ a ∈ range (k+1), multiplicity q k a * bits (a+1)) := by rw [p]
    _ ≤ ∑ a ∈ range (k+1), (2^x*x*multiplicity q k a + multiplicity q k a*(a+1)) := by
      rw [mul_sum]
      apply sum_le_sum
      intro a _
      rw [mul_left_comm]
      exact (Nat.mul_le_mul_left _ (bit_price a x)).trans_eq (by ring)
    _ = 2^x*x*layer q k + moment q k := by rw [sum_add_distrib,← mul_sum,total,moment]
    _ ≤ 2^x*x*layer q k + 2^(x+1)*layer q k := by gcongr
    _ = _ := by ring

theorem set_scale (q k : ℕ) : ∃ x, effort q k ≤ (x+2)*layer q k ∧
    losses (x+1) q k ≤ 4*layer q k := by
  have le : layer q k ≤ moment q k := by
    rw [← total,moment]
    exact sum_le_sum fun i _ => Nat.le_mul_of_pos_right _ (by omega)
  let v := layer q k
  let t := moment q k
  let x := Nat.log 2 (t/v)
  have pos : 0 < v := positive_layer _ _
  have some : 0 < t/v := Nat.div_pos le pos
  have l : 2^x * v ≤ t := (Nat.le_div_iff_mul_le pos).mp (Nat.pow_log_le_self 2 some.ne')
  have r : t < 2^(x+1)*v :=
    (Nat.div_lt_iff_lt_mul pos).mp (Nat.lt_pow_succ_log_self (by decide : 1 < 2) _)
  exact ⟨x,price_scale r.le,lost l⟩

theorem refund_bound (q n x : ℕ) : refund (x+1) q n * (2*(x+1)) ≤ n := by
  have le : refund (x+1) q n * (2*(x+1)*2^q) ≤ (2^q-1)*n := Nat.div_mul_le_self ..
  apply Nat.le_of_mul_le_mul_right _ (show 0 < 2^q by positivity)
  rw [mul_assoc]
  exact le.trans ((Nat.mul_le_mul_right _ (Nat.sub_le ..)).trans_eq (mul_comm ..))

theorem pay_back {N E V B : ℕ} (cost : N ≤ E + 30*V + B)
    (ideal : E ≤ (x+2)*V) (excess : B * (2*(x+1)) ≤ N) : N ≤ E + 62*V := by
  have limit : B ≤ 32*V := by
    by_contra! bad
    have d := Nat.mul_le_mul_right x bad.le
    nlinarith
  omega

end Knowing.Capacity
