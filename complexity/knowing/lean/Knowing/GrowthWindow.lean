import Knowing.OracleClique
import Knowing.SplitHeight
import Mathlib.Analysis.Complex.ExponentialBounds

/-! # A common scale for the table, vertices and noise parameters -/

noncomputable section
namespace Knowing.Packing.Smaller
open Finset
open scoped Classical

open Knowing.Packing.Split Cslib.Circuits.Monotone.RealWPluck

variable {x j a n k L : ℕ}

theorem volume_estimate (pos : 0 < k) (fit : k ≤ n) (cap : 3*n ≤ L*k) :
    n.choose k ≤ L^k := by
  have large : (3:ℝ)*n ≤ (L:ℝ)*k := by exact_mod_cast cap
  have step : Real.exp 1 / (k:ℝ) * n ≤ L := by
    rw [div_mul_eq_mul_div,div_le_iff₀ (by positivity)]
    exact (mul_le_mul_of_nonneg_right Real.exp_one_lt_three.le (Nat.cast_nonneg _)).trans large
  have v : (n.choose k : ℝ) ≤ (L:ℝ)^k :=
    (single_le_sum (f:=fun i => (n.choose i : ℝ)) (fun _ _ => by positivity)
      (self_mem_range_succ k)).trans ((Real.sum_choose_le_exp_pow fit).trans
        (pow_le_pow_left₀ (by positivity) step k))
  exact_mod_cast v

structure Window (x j a : ℕ) : Prop where
  eq : x = 2^j
  jpos : 1 ≤ j
  large : 16 ≤ a
  spare : 2^20 * (j*(a+1)+2) ≤ x

namespace Window
variable (g : Window x j a)
include g

theorem high : 2^20 ≤ x := by have := g.spare; omega
theorem pos : 0 < x := by have := g.high; omega
theorem far : 100*a + 32 ≤ x := by
  have := Nat.le_mul_of_pos_left (a+1) g.jpos
  have := g.spare
  omega

theorem power {u : ℕ} (one : 1 ≤ u) : x ≤ x^u :=
  (pow_one x).symm.le.trans (Nat.pow_le_pow_right g.pos one)

theorem big : 10 ≤ x^a := by
  have := g.high
  exact le_trans (by omega) (g.power (by have := g.large; omega))

theorem alphabet : x^a ≤ hrQ 2 (x^a) ∧ hrQ 2 (x^a) ≤ x^(a+1) := by
  constructor
  · have col := hrCol_lt_hrQ (by decide : 2 ≤ 2) (show max 10 2 ≤ x^a from g.big)
    have bits : 0 < hrBits 2 (x^a) := by unfold hrBits; omega
    exact le_trans (by omega : x^a ≤ 2*x^a) ((Nat.le_mul_of_pos_right _ bits).trans col.le)
  apply (alphabet_small g.big).trans
  rw [show digits (x^a) = j*a+2 by
    unfold digits; rw [g.eq,← pow_mul,Nat.log_pow (by decide)],pow_succ]
  rw [mul_comm 8192,mul_assoc]
  apply Nat.mul_le_mul_left
  have := g.spare
  rw [mul_add j,mul_one] at this
  omega

theorem rows : hrCol 2 (x^a) ≤ x^(a+1) :=
  (hrCol_lt_hrQ (by decide : 2 ≤ 2) g.big).le.trans g.alphabet.2

theorem cells : Fintype.card (Cells (x^a)) ≤ x^(2*a+2) := by
  rw [Fintype.card_prod,Fintype.card_fin,Fintype.card_fin,
    show 2*a+2=a+1+(a+1) by omega,pow_add]
  exact Nat.mul_le_mul g.rows g.alphabet.2

theorem multiplicities : 2*bins (Vector (x^a)) ≤ x^(a+2) := by
  have size : Fintype.card (Vector (x^a)) ≤ 2^(j*(a+1)*(2*x^a)) := by
    rw [Fintype.card_fun,Fintype.card_fin,Fintype.card_fin,hrD,pow_mul 2,pow_mul 2 j,← g.eq]
    exact Nat.pow_le_pow_left g.alphabet.2 _
  have cap := Nat.log_mono_right (b:=2) size
  rw [Nat.log_pow (by decide)] at cap
  have h : 4*(j*(a+1))+2 ≤ x := by have := g.spare; omega
  have le := Nat.mul_le_mul_left (x^a) h
  have large := g.big
  unfold bins
  rw [pow_succ,pow_succ]
  apply le_trans _ (Nat.le_mul_of_pos_right _ g.pos)
  linarith only [cap,le,large]

end Window

end Knowing.Packing.Smaller
