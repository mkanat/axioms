import Knowing.ModelSaving
import Knowing.RangeInteger

/-! # Rounding up the symbol weights increases total log cost by a bounded amount -/

noncomputable section
namespace Knowing.SpectralCode
open Finset
open scoped Classical

open Real

/-- a is the original mass and d the sum. A and D are integer
frequencies for a scale Q and alphabet of size r. -/
theorem penalty {a d A D Q r : ℝ} (mass : 0 < a) (sum : 0 < d) (den : 0 < D)
    (unit : 0 < Q) (up : Q*a ≤ A) (res : D ≤ Q*d+r) :
    -log (A/D) ≤ -log (a/d) + r/(Q*d) := by
  have pos := lt_of_lt_of_le (mul_pos unit mass) up
  have le := log_le_log (mul_pos unit mass) up
  have tail := log_le_sub_one_of_pos (div_pos den (mul_pos unit sum))
  have step : D / (Q*d) - 1 ≤ r / (Q*d) := by
    field_simp
    linarith
  rw [log_div den.ne' (mul_pos unit sum).ne', log_mul unit.ne' sum.ne'] at tail
  rw [log_mul unit.ne' mass.ne'] at le
  rw [log_div pos.ne' den.ne',log_div mass.ne' sum.ne']
  linarith

theorem total_penalty {n : ℝ} (pos : 1 ≤ n) :
    n * (8*n / (1024*n^3*(1/2))) + n^2 * (2/(1024*n^3)) ≤ 1 := by
  have h : 0 < n := by linarith
  field_simp
  linarith

end Knowing.SpectralCode
