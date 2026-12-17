import Knowing.AffineBound

/-! # Averaging a readout over unexamined input coordinates -/

noncomputable section
namespace Knowing.AffineAdvice
open Finset
open Matrix
open scoped Classical ComplexOrder

variable {I Z : Type} [Fintype I] [DecidableEq I] [Fintype Z] [Nonempty Z]
    (B : Z → Readout I)

def center := (Fintype.card Z:ℝ)⁻¹ • ∑ z, (B z).mat

omit [Nonempty Z] in
theorem center_sym : (center B).IsHermitian := by
  unfold center IsHermitian
  rw [conjTranspose_smul,star_trivial,conjTranspose_sum]
  congr 1
  exact sum_congr rfl fun z _ => (B z).sym.eq

theorem total : ∑ z, (B z).mat = (Fintype.card Z:ℝ) • center B :=
  (smul_inv_smul₀ (by exact_mod_cast (Fintype.card_ne_zero (α:=Z))) _).symm

theorem center_bound : (1 - (center B)^2).PosSemidef := by
  let L z := 1 - (B z).mat ^ 2 + ((B z).mat - center B)ᴴ * ((B z).mat - center B)
  have pos : (∑ z, L z).PosSemidef :=
    posSemidef_sum _ fun z _ => (B z).contract.add (posSemidef_conjTranspose_mul_self _)
  have identity (z) : L z = 1 - (B z).mat * center B - center B * (B z).mat + (center B)^2 := by
    dsimp [L]
    rw [conjTranspose_sub,(B z).sym.eq,(center_sym B).eq]
    noncomm_ring
  have eq : ∑ z, L z = (Fintype.card Z:ℝ) • (1 - (center B)^2) := by
    simp only [identity,sum_add_distrib,sum_sub_distrib,sum_const,card_univ,←sum_mul,
      ←mul_sum,total,smul_mul_assoc,mul_smul_comm,Nat.cast_smul_eq_nsmul,smul_sub,sq]
    abel
  rw [eq] at pos
  have hn : 0 < (Fintype.card Z:ℝ) := Nat.cast_pos.mpr Fintype.card_pos
  have c := pos.smul (show 0 ≤ (Fintype.card Z:ℝ)⁻¹ from by positivity)
  rwa [inv_smul_smul₀ hn.ne'] at c

def marginal : Readout I := ⟨center B,center_sym B,center_bound B⟩

theorem marginal_success (R : Operator I) (y : Bool) :
    (marginal B).success R y =
      (∑ z, (B z).success R y) / Fintype.card Z := by
  have hn : 0 < (Fintype.card Z:ℝ) := Nat.cast_pos.mpr Fintype.card_pos
  simp only [Readout.success,marginal,center,expect,smul_mul_assoc,sum_mul,trace_smul,
    re_scale,trace_sum,Complex.re_sum,←sum_div,sum_add_distrib,sum_const,card_univ,
    nsmul_eq_mul,←mul_sum]
  field_simp

end Knowing.AffineAdvice
