import Knowing.Inversions
import CslibFrontier.Computability.Circuit.Monotone.RealWPluck.HarnikRazLowerBound
import CslibFrontier.Computability.Circuit.Monotone.RealWPluck.HarnikRazParams

/-! # The library lower bound for a polynomial graph -/

noncomputable section
namespace Knowing.Packing
open Finset Inversions
open scoped Classical

open Cslib.Circuits.Monotone.RealWPluck

theorem cost_real {l s : ℕ} (big : 10 ≤ l)
    (C : MonotoneRealCircuit 2 (hrN 2 l) s)
    (exactly : ComputesBoolFn C (harnikRazFn 2 (hrN 2 l))) : 4^l ≤ 2*s := by
  have le := hrN_mono_from (k:=2) (by decide) (ℓ₁:=10) (by decide) big
  have lower := (harnikRaz_exact_size_lb (by decide) le C exactly).2
  rw [hrEll_hrN (by decide) (by exact big)] at lower
  have g : (4:ℝ)^l ≤ 2*s := by
    norm_num at lower
    linarith [show (0:ℝ) ≤ 4^l by positivity]
  exact_mod_cast g

end Knowing.Packing
