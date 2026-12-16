import Knowing.OracleHeight

/-! # The total false-positive cost of all possible short triggers -/

noncomputable section
namespace Knowing.Packing.Smaller
open Finset
open scoped Classical

variable {x j a t n Z H h E : ℕ}

theorem clear_slack (cap : Z*(H*(n^2*3^h+1)) ≤ 2^E) :
    (Z:ℝ) * (H * (slack n h (1/2^E)+1/2^E)) ≤ 1 := by
  have b : (Z:ℝ)*(H*((n:ℝ)^2*3^h+1)) ≤ 2^E := by exact_mod_cast cap
  rw [slack]
  push_cast
  rw [← mul_assoc ((n:ℝ)^2),← add_one_mul,← mul_assoc,← mul_assoc,← mul_div_assoc,mul_one,
    div_le_one (by positivity)]
  linarith only [b]

namespace Window
variable (g : Window x j a)
include g

theorem trigger_count (t : ℕ) :
    (Fintype.card (Cells (x^a)) + t).choose t ≤ x^((2*a+3)*t) := by
  have h := g.high
  have p := pow_pos g.pos (2*a+2)
  apply (Nat.choose_add_le_add_one_pow ..).trans
  rw [pow_mul x _ t]
  apply Nat.pow_le_pow_left
  rw [pow_succ x (2*a+2)]
  have mult := Nat.mul_le_mul_left (x^(2*a+2)) (by omega : 2 ≤ x)
  have := g.cells
  omega

theorem overhead (le : n^2 ≤ x^(3*a)) :
    n^2*3^(depth j a)+1 ≤ x^(9*a+3) := by
  have b := Nat.mul_le_mul le g.branching
  rw [← pow_add,show 3*a+(6*a+2)=9*a+2 by omega] at b
  have h := g.high
  have p := pow_pos g.pos (9*a+2)
  rw [pow_succ x (9*a+2)]
  have mult := Nat.mul_le_mul_left (x^(9*a+2)) (by omega : 2 ≤ x)
  omega

theorem digits_error (tp : 1 ≤ t) :
    j*(t+1+((2*a+3)*t+(9*a+3))) ≤ x*t := by
  have b : t+1+((2*a+3)*t+(9*a+3)) ≤ 16*(a+1)*t := by
    linarith only [tp,Nat.le_mul_of_pos_right a tp,Nat.zero_le (a*t)]
  apply (Nat.mul_le_mul_left j b).trans
  rw [← mul_assoc]
  apply Nat.mul_le_mul_right
  rw [mul_left_comm]
  have := g.spare
  omega

theorem false_cost (tp : 1 ≤ t) (le : n^2 ≤ x^(3*a)) :
    (reserve t:ℝ) * (((Fintype.card (Cells (x^a))+t).choose t:ℝ) *
      (slack n (depth j a) (1/2^(x*t)) + 1/2^(x*t))) ≤ 1 := by
  apply clear_slack
  apply (Nat.mul_le_mul g.allowance
    (Nat.mul_le_mul (g.trigger_count t) (g.overhead le))).trans
  rw [← pow_add,← pow_add,g.eq,← pow_mul 2 j,← g.eq]
  exact Nat.pow_le_pow_right (by decide) (g.digits_error tp)

end Window

end Knowing.Packing.Smaller
