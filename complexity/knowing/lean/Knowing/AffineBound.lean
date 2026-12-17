import Knowing.FourierObservable

/-! # An affine function at which no advice state beats the critical error -/

noncomputable section
namespace Knowing.AffineAdvice
open Finset
open Matrix
open scoped Classical ComplexOrder

open Batch

variable {I : Type} [Fintype I] [DecidableEq I] {m : ℕ}

def accuracy (B : Masks m → Readout I) (R : Operator I) (a : Masks m) (s : Bool) :=
  (∑ x, (B x).success R (affine a s x)) / Fintype.card (Masks m)

omit [DecidableEq I] in
theorem expect_mode (A : Masks m → Operator I) (a : Masks m) (R : Operator I) :
    expect (mode A a) R = ∑ x, coeff a x * expect (A x) R := by
  simp only [mode,expect,sum_mul,trace_sum,smul_mul_assoc,trace_smul,Complex.re_sum,re_scale]

theorem agreement (B : Masks m → Readout I) (R : Operator I) (a : Masks m) (s : Bool) :
    accuracy B R a s =
      (1 + sign s * expect (mode (fun x => (B x).mat) a) R) / 2 := by
  have pos : 0 < (Fintype.card (Masks m):ℝ) := Nat.cast_pos.mpr Fintype.card_pos
  have factor (x : Masks m) :
      sign (affine a s x) * expect (B x).mat R =
        (Fintype.card (Masks m):ℝ) * (sign s * (coeff a x * expect (B x).mat R)) := by
    rw [affine,sign_xor,coeff]
    field_simp
  simp only [accuracy,Readout.success,factor,expect_mode,←sum_div,sum_add_distrib,
    sum_const,card_univ,nsmul_eq_mul,←mul_sum]
  field_simp

def moment (B : Masks m → Readout I) (a : Masks m) (k : ℕ) :=
  ((mode (fun x => (B x).mat) a)^k).trace.re

theorem small (B : Masks m → Readout I)
    (dim : Fintype.card I ≤ Fintype.card (Masks m)) :
    ∃ a, moment B a 2 ≤ 1 := by
  by_contra! high
  have hl := sum_lt_sum_of_nonempty (univ_nonempty (α:=Masks m)) fun a _ => high a
  have cap : (Fintype.card I:ℝ) ≤ Fintype.card (Masks m) := by exact_mod_cast dim
  simp only [sum_const,card_univ,nsmul_eq_mul,mul_one] at hl
  exact (not_lt.mpr ((average B).trans cap)) hl

/-- Every slope passing the second-moment test works. Its offset is
determined by a strict comparison of the third moment with zero. -/
theorem select (B : Masks m → Readout I) (a : Masks m) (ha : moment B a 2 ≤ 1)
    {R : Operator I} (state : State R) :
    accuracy B R a (offset (moment B a 3)) ≤ 1 - error := by
  rw [agreement,error]
  have h := test (mode_sym (fun x => (B x).mat) (fun x => (B x).sym) a) ha state
  unfold moment
  linarith only [h]

/-- The order of the quantifiers is essential. The adverse label and
its sign are fixed before seeing any advice for this decoder. -/
theorem hard (B : Masks m → Readout I)
    (dim : Fintype.card I ≤ Fintype.card (Masks m)) :
    ∃ a : Masks m, ∃ s : Bool, ∀ R : Operator I, State R →
      accuracy B R a s ≤ 1 - error := by
  obtain ⟨a,ha⟩ := small B dim
  exact ⟨a,offset (moment B a 3),fun _ state => select B a ha state⟩

end Knowing.AffineAdvice
