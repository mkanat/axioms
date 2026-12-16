import Knowing.CellPairs
import Mathlib.Data.Nat.Choose.Vandermonde

/-! # A vertex lower bound on every conjunction projection to CLIQUE -/

noncomputable section
namespace Knowing.Packing.Split
open Finset Inversions
open scoped Classical

open Cslib.Circuits.Monotone.RealWPluck
variable {n l M Q k : ℕ}

theorem sum_binom_le (n t : ℕ) :
    (∑ j ∈ range (t+1), n.choose j) ≤ (n+t).choose t := by
  rw [Nat.add_choose_eq,Finset.Nat.sum_antidiagonal_eq_sum_range_succ_mk]
  exact sum_le_sum fun i _ =>
    Nat.le_mul_of_pos_right _ (Nat.choose_pos (Nat.sub_le t i))

theorem estimate (pos : 0 < l)
    (lower : M.choose l * Q^l ≤ ∑ j ∈ range (2*l+1), n.choose j) :
    (M+1-l)*Q*(l+1) ≤ (n+2*l)^2 := by
  have h := lower.trans (sum_binom_le ..)
  have f := Nat.factorial_mul_pow_le_factorial (m:=l) (n:=l)
  rw [← two_mul] at f
  have cap := Nat.mul_le_mul f h
  have bound : ((M+1-l)*Q*(l+1))^l ≤ ((n+2*l)^2)^l := calc
    _ = (M+1-l)^l * Q^l * (l+1)^l := by simp only [mul_pow]
    _ ≤ M.descFactorial l * Q^l * (l+1)^l := by
      gcongr
      exact Nat.pow_sub_le_descFactorial M l
    _ = l.factorial * (l+1)^l * (M.choose l * Q^l) := by
      rw [Nat.descFactorial_eq_factorial_mul_choose]
      ring
    _ ≤ (2*l).factorial * (n+2*l).choose (2*l) := cap
    _ ≤ _ := by
      rw [← Nat.descFactorial_eq_factorial_mul_choose,← pow_mul]
      exact Nat.descFactorial_le_pow ..
  exact le_of_not_gt fun gt => bound.not_gt (Nat.pow_lt_pow_left gt pos.ne')

theorem vertex_bound (big : 10 ≤ l) (m : CellMap (Cells l) n)
    (correct : m.realizes k containsGraph) :
    hrCol 2 l * hrQ 2 l * l ≤ 8*n^2 := by
  have a := estimate (by omega : 0 < l) (endpoint_count big m correct)
  have few : 2*l ≤ hrCol 2 l := Nat.le_mul_of_pos_right _ (show 0 < hrBits 2 l by unfold hrBits; omega)
  have q := hrCol_lt_hrQ (by decide : 2 ≤ 2) big
  have le : 2*l ≤ n := by
    have first : (4*l)^2 ≤ (hrCol 2 l + 1 - l)*hrQ 2 l*(l+1) := calc
      _ = l*16*l := by ring
      _ ≤ _ := by gcongr <;> omega
    exact le_of_not_gt fun gt => (first.trans a).not_gt
      (Nat.pow_lt_pow_left (by omega) (by decide))
  calc
    _ ≤ 2*(hrCol 2 l+1-l)*hrQ 2 l*(l+1) := by gcongr <;> omega
    _ = 2*((hrCol 2 l+1-l)*hrQ 2 l*(l+1)) := by ring
    _ ≤ 2*(n+2*l)^2 := Nat.mul_le_mul_left _ a
    _ ≤ 2*(n+n)^2 := by gcongr
    _ = _ := by ring

end Knowing.Packing.Split
