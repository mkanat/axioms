import Knowing.BinaryReadout
import Knowing.MissingColumn

/-! # Parseval's identity for the sign observables of a decoder -/

noncomputable section
namespace Knowing.AffineAdvice
open Finset
open Matrix
open scoped Classical ComplexOrder

open Batch

variable {I : Type} [Fintype I] [DecidableEq I] {m : ℕ}

/-- The label a specifies the slope. Query x asks for its binary inner product. -/
def parity (a x : Masks m) : Bool := x ⬝ᵥ a

def affine (a : Masks m) (s : Bool) (x : Masks m) : Bool := s ^^ parity a x

theorem orthogonal (x y : Masks m) :
    ∑ a, sign (parity a x) * sign (parity a y) =
      if x = y then (Fintype.card (Masks m):ℝ) else 0 :=
  Table.walsh_product x y

def coeff (a x : Masks m) := sign (parity a x) / (Fintype.card (Masks m):ℝ)

theorem column (x y : Masks m) :
    (∑ a, coeff a x * coeff a y) =
      if x = y then (Fintype.card (Masks m):ℝ)⁻¹ else 0 := by
  simp only [coeff,div_mul_div_comm,←sum_div,orthogonal]
  split
  · have pos : 0 < (Fintype.card (Masks m):ℝ) := Nat.cast_pos.mpr Fintype.card_pos
    field_simp
  simp

def mode (A : Masks m → Operator I) (a : Masks m) :=
  ∑ x, coeff a x • A x

omit [Fintype I] [DecidableEq I] in
theorem mode_sym (A : Masks m → Operator I) (h : ∀ x, (A x).IsHermitian) (a : Masks m) :
    (mode A a).IsHermitian := by
  unfold IsHermitian mode
  simp only [conjTranspose_sum,conjTranspose_smul,star_trivial]
  exact sum_congr rfl fun x _ => by rw [(h x).eq]

theorem product (A : Masks m → Operator I) (a : Masks m) :
    mode A a ^ 2 =
      ∑ p : Masks m × Masks m, (coeff a p.1 * coeff a p.2) • (A p.1 * A p.2) := by
  rw [mode,sq,Fintype.sum_prod_type,sum_mul]
  apply sum_congr rfl
  intro x _
  rw [mul_sum]
  apply sum_congr rfl
  intro y _
  rw [smul_mul_assoc,mul_smul_comm,smul_smul]

theorem parseval (A : Masks m → Operator I) :
    ∑ a, (mode A a)^2 =
      ∑ x, (Fintype.card (Masks m):ℝ)⁻¹ • (A x ^ 2) := by
  simp_rw [product]
  rw [sum_comm,Fintype.sum_prod_type]
  apply sum_congr rfl
  intro x _
  simp only [←sum_smul,column,ite_smul,zero_smul,sum_ite_eq,mem_univ,↓reduceIte,sq]

theorem re_scale (r : ℝ) (z : ℂ) : (r • z).re = r * z.re := by
  rw [RCLike.real_smul_eq_coe_mul]
  simp

theorem average (B : Masks m → Readout I) :
    (∑ a, (mode (fun x => (B x).mat) a ^ 2).trace.re) ≤ (Fintype.card I:ℝ) := by
  have pos : 0 < (Fintype.card (Masks m):ℝ) := Nat.cast_pos.mpr Fintype.card_pos
  rw [←Complex.re_sum,←trace_sum,parseval,trace_sum,Complex.re_sum]
  calc
    _ ≤ ∑ _x : Masks m, (Fintype.card (Masks m):ℝ)⁻¹ * (Fintype.card I:ℝ) := by
      apply sum_le_sum
      intro x _
      rw [trace_smul,re_scale]
      exact mul_le_mul_of_nonneg_left (B x).energy (by positivity)
    _ = _ := by simp only [sum_const,card_univ,nsmul_eq_mul]; field_simp

end Knowing.AffineAdvice
