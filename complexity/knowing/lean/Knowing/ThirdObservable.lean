import Knowing.ThirdScalars

/-! # The two-entry columns give a projective binary measurement -/

noncomputable section
namespace Knowing.AffineAdvice.Three
open Finset Batch
open Matrix
open scoped Classical ComplexOrder

def raw (x : X) (y : Y) : Operator Wire := Matrix.of fun i j =>
  (if i = j then diagEntry x y j else 0) +
  (if i = shift x j then edge x y j else 0)

theorem hermitian (x : X) (y : Y) : (raw x y)ᴴ = raw x y := by
  ext i j
  by_cases h : i = j
  · subst i
    simp [raw,Ne.symm (geometry x j).2,diag_star]
  by_cases f : i = shift x j
  · subst i
    simp [raw,h,Ne.symm h,(geometry x j).1,edge_flip]
  have g : j ≠ shift x i := fun h => f (by rw [h,(geometry x i).1])
  simp [raw,h,Ne.symm h,f,g]

theorem column (x : X) (y : Y) (M : Operator Wire) (i j : Wire) :
    (M * raw x y) i j = M i j * diagEntry x y j +
      M i (shift x j) * edge x y j := by
  simp [Matrix.mul_apply,raw,mul_add,sum_add_distrib,mul_ite]

theorem raw_sq (x : X) (y : Y) : raw x y * raw x y = (9:ℂ) • (1 : Operator Wire) := by
  ext i j
  rw [column,Matrix.smul_apply,Matrix.one_apply,smul_eq_mul]
  by_cases h : i = j
  · subst i
    simp [raw,(geometry x j).1,(geometry x j).2.symm,diag_sq,edge_flip]
    change 1 + star (edge x y j) * edge x y j = 9
    rw [mul_comm (star (edge x y j)),edge_sq]
    norm_num
  by_cases f : i = shift x j
  · subst i
    simp [raw,h,(geometry x j).1,diag_flip]
    ring
  simp [raw,h,f,(geometry x j).1]

def observable (x : X) (y : Y) := (3:ℂ)⁻¹ • raw x y

theorem projective (x : X) (y : Y) : observable x y * observable x y = 1 := by
  rw [observable,smul_mul_assoc,mul_smul_comm,raw_sq,smul_smul,smul_smul]
  norm_num

def measurement (x : X) (y : Y) : Readout Wire where
  mat := observable x y
  sym := by simp [IsHermitian,observable,hermitian]
  contract := by rw [sq,projective,sub_self]; exact PosSemidef.zero

end Knowing.AffineAdvice.Three
