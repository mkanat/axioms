import Knowing.GridTable

/-! # Summing the tails of the rational model for every alphabet radius -/

noncomputable section
namespace Knowing.SpectralCode
open Finset
open scoped Classical

namespace Alphabet

private theorem tail {n m : ℕ} (large : 8 ≤ n) (far : 16*n ≤ m) :
    mass m ≤ 1 / 2^(n+6) := by
  have h : n+6 ≤ exponent m := by
    unfold exponent
    rw [Nat.le_div_iff_mul_le (by decide : 0 < 512)]
    refine le_trans ?_ (Nat.pow_le_pow_left far 2)
    obtain ⟨a,rfl⟩ := Nat.exists_eq_add_of_le large
    nlinarith
  have low : (top m : ℝ) ≤ 1024 := by
    exact_mod_cast Nat.sub_le 1024 (m^2%512)
  exact div_le_div₀ (by norm_num) (by linarith : (top m : ℝ)/1024 ≤ 1)
    (by positivity) (pow_le_pow_right₀ (by norm_num) h)

private theorem reserve (s : Shift) (n : ℕ) (start : 8 ≤ n) :
    window mass s.val n + 1 / 2^(n+4) ≤ 25/8 := by
  induction n, start using Nat.le_induction with
  | base => norm_num; linarith [central s]
  | succ n h ih =>
    have a := s.isLt
    have h₁ := tail h (show 16*n ≤ 16*(n+1)-s.val by omega)
    have h₂ := tail h (show 16*n ≤ 16*(n+1)+s.val by omega)
    have e : 1 / (2:ℝ)^(n+4) = 1 / 2^(n+1+4) + 2 * (1 / 2^(n+6)) := by
      rw [show n+1+4 = n+4+1 by omega,show n+6 = n+4+2 by omega,pow_add,pow_add]
      field_simp
      ring
    rw [window]
    linarith

theorem normalization (s : Shift) (n : ℕ) : window mass s.val n ≤ 25/8 := by
  have h : window mass s.val n ≤ window mass s.val (max 8 n) := by
    generalize ht : max 8 n = t
    have le : n ≤ t := by omega
    clear ht
    induction t, le using Nat.le_induction with
    | base => exact le_rfl
    | succ t _ ih =>
      rw [window]
      exact le_trans ih (le_trans (le_add_of_nonneg_right (by unfold mass; positivity))
        (le_add_of_nonneg_right (by unfold mass; positivity)))
  exact h.trans ((le_add_of_nonneg_right (by positivity)).trans
    (reserve s _ (le_max_left _ _)))

end Alphabet

end Knowing.SpectralCode
