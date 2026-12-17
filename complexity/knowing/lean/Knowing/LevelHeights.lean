import Knowing.LayerTotals

/-! # The total height is linear in the number of leaves at moderate density -/

noncomputable section
namespace Knowing.Capacity
open Finset
open scoped Classical

variable {q k : ℕ}

theorem rise (q k : ℕ) :
    heights (q+1) k + 1 = heights q k + layer (q+1) k := by
  induction q generalizing k with
  | zero =>
    cases k with
    | zero => simp [heights,costs,zero_layer]
    | succ k => rw [layer_add,layer_zero,layer_zero]; simp [heights,costs]
  | succ q ih =>
    cases k with
    | zero => simp [heights,costs,zero_layer]
    | succ k =>
      have l := ih (k+1)
      have r := ih k
      unfold heights at *
      rw [layer_add,costs]
      conv_rhs => rw [costs]
      omega

theorem larger (big : q+1 ≤ 4*(k+1)) :
    layer q (k+1) ≤ 4*layer q k := by
  have sub : q.choose k ≤ layer q k := by rw [layer,sum_range_succ]; omega
  have eq := Nat.add_one_mul_choose_eq q k
  rw [Nat.choose_succ_succ'] at eq
  have e : q.choose k + q.choose (k+1) ≤ 4*q.choose k := by
    apply Nat.le_of_mul_le_mul_right _ (show 0 < k+1 by omega)
    rw [← eq]
    exact (Nat.mul_le_mul_right _ big).trans_eq (by ring)
  rw [layer,sum_range_succ]
  change layer q k + q.choose (k+1) ≤ _
  omega

theorem high (big : q ≤ 4*k) : heights q k ≤ 5*layer q k := by
  induction q with
  | zero => simp [heights,costs]
  | succ q ih =>
    cases k with
    | zero => omega
    | succ k =>
      have a := ih (by omega)
      have b := larger big
      have e := rise q (k+1)
      rw [layer_add] at e ⊢
      omega

theorem smaller (small : 4*(k+1) ≤ q) : 3*layer q k ≤ layer q (k+1) := by
  have step (i) (hi : i ∈ range (k+1)) : 3*q.choose i ≤ q.choose (i+1) := by
    have d : 4*(i+1) ≤ q+1 := by have := mem_range.mp hi; omega
    have eq := Nat.add_one_mul_choose_eq q i
    rw [Nat.choose_succ_succ'] at eq
    have e : 4*q.choose i ≤ q.choose i + q.choose (i+1) := by
      apply Nat.le_of_mul_le_mul_right _ (show 0 < i+1 by omega)
      rw [← eq]
      apply le_trans _ (Nat.mul_le_mul_right (q.choose i) d)
      exact le_of_eq (by ring)
    omega
  unfold layer
  rw [sum_range_succ' (fun i => q.choose i) (k+1),mul_sum]
  exact (sum_le_sum step).trans (Nat.le_add_right _ _)

def moment (q k : ℕ) := ∑ a ∈ range (k+1), multiplicity q k a * (a+1)

theorem moment_add (q k : ℕ) : moment q (k+1) = layer q (k+1) + moment q k := by
  unfold moment
  rw [← total,sum_range_succ' (fun a => multiplicity q (k+1) a * (a+1)),
    sum_range_succ' (multiplicity q (k+1))]
  simp only [multiplicity,Nat.add_sub_add_right,mul_add,mul_one,sum_add_distrib]
  omega

theorem moment_cap (small : 4*k ≤ q) : moment q k ≤ 2*layer q k := by
  induction k with
  | zero => simp [moment,multiplicity,layer]
  | succ k ih =>
    rw [moment_add]
    have a := ih (by omega)
    have b := smaller small
    omega

theorem sparse_effort (small : 4*k ≤ q) : effort q k ≤ 2*layer q k := by
  apply le_trans _ (moment_cap small)
  have e := prices (fun a => bits (a+1)) q k
  rw [cost_eq] at e
  apply le_trans (Nat.le_add_right _ (bits (k+1)))
  rw [e]
  exact sum_le_sum fun i _ => Nat.mul_le_mul_left _
    (Nat.clog_le_of_le_pow (Nat.lt_pow_self (by decide : 1 < 2)))

end Knowing.Capacity
