import Knowing.GridMass
import Mathlib.Analysis.Convex.SpecificFunctions.Basic
import Mathlib.Analysis.Complex.ExponentialBounds

/-! # The cost of one rationally weighted grid symbol -/

noncomputable section
namespace Knowing.SpectralCode
open Finset
open scoped Classical

namespace Alphabet
open Real

private theorem chord {r : ℝ} (lo : 0 ≤ r) (hi : r ≤ 1) :
    -(r * log 2) ≤ log (1-r/2) := by
  have h := strictConcaveOn_log_Ioi.concaveOn.2
    (show (1:ℝ) ∈ Set.Ioi (0:ℝ) by norm_num)
    (show (1/2:ℝ) ∈ Set.Ioi (0:ℝ) by norm_num)
    (sub_nonneg.mpr hi) lo (by ring)
  rw [smul_eq_mul,smul_eq_mul,smul_eq_mul,smul_eq_mul,log_one,
    log_div one_ne_zero (by norm_num : (2:ℝ) ≠ 0),log_one,
    show (1-r)*1 + r*(1/2) = 1-r/2 by ring] at h
  linarith

theorem mass_pos (m : ℕ) : 0 < mass m := by
  have p : 0 < top m := by unfold top; omega
  unfold mass
  positivity

theorem lower (m : ℕ) :
    -(((m:ℝ)/16)^2/2 * log 2) ≤ log (mass m) := by
  let k := m^2%512
  have sm : k < 512 := Nat.mod_lt _ (by decide)
  have hi : (k:ℝ) < 512 := by exact_mod_cast sm
  have value : (top m : ℝ) / 1024 = 1 - ((k:ℝ)/512)/2 := by
    change ((↑(1024-k) : ℝ) / 1024) = _
    rw [Nat.cast_sub (by omega : k ≤ 1024)]
    push_cast
    ring
  have id : (k:ℝ) + 512*exponent m = (m:ℝ)^2 := by
    exact_mod_cast Nat.mod_add_div (m^2) 512
  have ch := chord (show (0:ℝ) ≤ k/512 by positivity) (by linarith)
  unfold mass
  rw [value,log_div (by linarith) (by positivity),log_pow]
  linarith only [ch,congrArg (· * log 2) id]

theorem cost {d : ℝ} (pos : 0 < d) (bound : d ≤ 25/8) (m : ℕ) :
    -log (mass m / d) ≤ (7/10) * (33/20 + ((m:ℝ)/16)^2/2) := by
  have p : log d ≤ (33/20) * log 2 := by
    have h := log_le_log (show 0 < d^20 by positivity)
      ((pow_le_pow_left₀ pos.le bound 20).trans (by norm_num : (25/8:ℝ)^20 ≤ 2^33))
    rw [log_pow,log_pow] at h
    norm_num at h
    linarith
  have q : log 2 ≤ 7/10 := by linarith [Real.log_two_lt_d9]
  rw [log_div (mass_pos m).ne' pos.ne']
  linarith only [lower m,p,q,mul_le_mul_of_nonneg_left q (sq_nonneg ((m:ℝ)/16))]

end Alphabet

end Knowing.SpectralCode
