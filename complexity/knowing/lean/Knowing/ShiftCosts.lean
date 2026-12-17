import Knowing.CommonShift

/-! # The integer rounding rule and the two bounds for the whole vector -/

noncomputable section
namespace Knowing.SpectralCode
open Finset
open scoped Classical

def slot (z : ℤ) : Shift := ⟨(z % 16).toNat, by omega⟩

private theorem rem (z : ℤ) (s : Shift) :
    ((slot z-s).val : ℤ) = (z-s.val)%16 := by
  rw [Fin.val_sub]
  simp only [slot]
  have h := s.isLt
  omega

def grid (x : ℝ) (s : Shift) : ℝ :=
  (s.val + 16 * (((⌊16*x+8⌋ - s.val) / 16 : ℤ) : ℝ)) / 16

private theorem rule (x : ℝ) (s : Shift) :
    grid x s = x + rotate (slot ⌊16*x+8⌋) (Int.fract (16*x+8)) s := by
  have h := Int.emod_add_mul_ediv (⌊16*x+8⌋ - s.val) 16
  rw [← rem] at h
  have e := congrArg (Int.cast : ℤ → ℝ) h
  push_cast at e
  unfold grid rotate residual
  linarith [Int.floor_add_fract (16*x+8)]

theorem close (x : ℝ) (s : Shift) :
    -1/2 < grid x s - x ∧ grid x s - x ≤ 1/2 := by
  rw [rule,add_sub_cancel_left]
  unfold rotate residual
  have h : ((slot ⌊16*x+8⌋-s).val : ℝ) ≤ 15 := by
    exact_mod_cast Nat.le_of_lt_succ (slot ⌊16*x+8⌋-s).isLt
  exact ⟨by linarith [Int.fract_lt_one (16*x+8)],
    by linarith [Int.fract_nonneg (16*x+8),Nat.cast_nonneg (α := ℝ) (slot ⌊16*x+8⌋-s).val]⟩

variable {V : Type*} [Fintype V] (x : V → ℝ)

def rounded (s : Shift) (i : V) : ℝ := grid (x i) s

theorem errors :
    ∑ s, square (rounded x s - x) ≤ Fintype.card V * (43/32:ℝ) := by
  unfold square
  rw [sum_comm]
  refine le_trans (sum_le_sum (g := fun _ => (43/32:ℝ)) ?_) (by simp)
  intro i _
  simp only [Pi.sub_apply,rounded,rule,add_sub_cancel_left]
  exact (moments _ (Int.fract_nonneg _) (Int.fract_lt_one _).le).2

theorem lengths (h : square x = 3*(Fintype.card V : ℝ)/2) :
    ∑ s, square (rounded x s) ≤ Fintype.card V * (24+5/4+43/32:ℝ) := by
  unfold square
  rw [sum_comm]
  simp only [rounded,rule]
  refine le_trans (sum_le_sum (fun i _ => coordinate _ (x i)
    (Int.fract_nonneg (16*x i+8)) (Int.fract_lt_one _).le)) ?_
  rw [sum_add_distrib,← mul_sum,sum_const,card_univ,nsmul_eq_mul]
  unfold square at h
  linarith

end Knowing.SpectralCode
