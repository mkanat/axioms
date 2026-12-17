import Knowing.PriceEdges
import Mathlib.Algebra.Group.Fin.Basic

/-! # Moments of the nearest point on sixteen shifted integer grids -/

noncomputable section
namespace Knowing.SpectralCode
open Finset
open scoped Classical

abbrev Shift := Fin 16

def residual (r : ℝ) (i : Shift) : ℝ := (8-r-i.val)/16

def rotate (k : Shift) (r : ℝ) (s : Shift) : ℝ := residual r (k-s)

private theorem first (k : Shift) (r : ℝ) :
    ∑ s, rotate k r s = 1/2-r := by
  change (∑ s, residual r (Equiv.subLeft k s)) = _
  rw [Equiv.sum_comp]
  norm_num [residual,Shift,Fin.sum_univ_succ]
  ring

private theorem second (k : Shift) (r : ℝ) :
    ∑ s, (rotate k r s)^2 = 43/32+(r^2-r)/16 := by
  change (∑ s, (residual r (Equiv.subLeft k s))^2) = _
  rw [(Equiv.subLeft k).sum_comp (fun s => (residual r s)^2)]
  norm_num [residual,Shift,Fin.sum_univ_succ]
  ring

theorem moments (k : Shift) {r : ℝ} (low : 0 ≤ r) (high : r ≤ 1) :
    |∑ s, rotate k r s| ≤ 1/2 ∧ ∑ s, (rotate k r s)^2 ≤ 43/32 := by
  rw [first,second,abs_le]
  exact ⟨⟨by linarith,by linarith⟩,by nlinarith⟩

theorem coordinate (k : Shift) (x : ℝ) {r : ℝ} (low : 0 ≤ r) (high : r ≤ 1) :
    ∑ s, (x + rotate k r s)^2 ≤ (16+2/5)*x^2 + (5/8+43/32) := by
  simp only [add_sq, sum_add_distrib, ← mul_sum, sum_const, card_univ, Shift,
    Fintype.card_fin, nsmul_eq_mul, Nat.cast_ofNat]
  have h := moments k low high
  have cross : 2*x*(∑ s, rotate k r s) ≤ |x| := by
    refine le_trans (le_abs_self _) ?_
    rw [abs_mul,abs_mul,abs_of_pos (by norm_num : (0:ℝ) < 2)]
    linarith [mul_le_mul_of_nonneg_left h.1 (abs_nonneg x)]
  have p := sq_nonneg (4*|x|-5)
  nlinarith [h.2,sq_abs x]

end Knowing.SpectralCode
