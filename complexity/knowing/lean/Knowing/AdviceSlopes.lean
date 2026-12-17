import Knowing.AdviceDiagonal

/-! # The trace rule for any nonempty selection of affine slopes -/

noncomputable section
namespace Knowing.AffineAdvice
open Finset
open Matrix
open scoped Classical ComplexOrder

open Batch

variable {I : Type} [Fintype I] {b : ℝ}

/-- Rescale the power sums to the unit-square budget. -/
theorem oriented (a : I → ℝ) (pos : 0 < b) (bound : ∑ i, a i ^ 2 ≤ 2 * b^2)
    (i : I) : sign (offset (∑ j, a j ^ 3)) * a i ≤ b := by
  let c := beta / b
  have cp : 0 < c := div_pos beta_pos pos
  have eq : c^2 * (2*b^2) = 1 := by
    dsimp [c]
    rw [div_pow,beta_sq]
    field_simp
  have scaled : ∑ j, (c * a j)^2 ≤ 1 := by
    simp only [mul_pow,←mul_sum]
    exact (mul_le_mul_of_nonneg_left bound (sq_nonneg c)).trans_eq eq
  have e : offset (∑ j, (c*a j)^3) = offset (∑ j, a j^3) := by
    simp only [mul_pow,←mul_sum,offset,mul_pos_iff_of_pos_left (pow_pos cp 3)]
  have h := orientation (fun j => c * a j) scaled i
  rw [e,mul_left_comm] at h
  apply le_of_mul_le_mul_left _ cp
  exact h.trans_eq (div_mul_cancel₀ beta pos.ne').symm

variable [DecidableEq I] {m : ℕ}

theorem moment_nonneg (B : Masks m → Readout I) (a : Masks m) :
    0 ≤ moment B a 2 := by
  rw [moment,moments (mode_sym _ (fun x => (B x).sym) a)]
  exact sum_nonneg fun j _ => sq_nonneg _

theorem selected_small (B : Masks m → Readout I) (S : Finset (Masks m)) (h : S.Nonempty)
    (room : (Fintype.card I:ℝ) ≤ S.card * (2*b^2)) :
    ∃ a ∈ S, moment B a 2 ≤ 2*b^2 := by
  by_contra! high
  have hl := sum_lt_sum_of_nonempty h high
  have total : ∑ a ∈ S, moment B a 2 ≤ (Fintype.card I:ℝ) :=
    (sum_le_sum_of_subset_of_nonneg (subset_univ S)
      (fun a _ _ => moment_nonneg B a)).trans (average B)
  simp only [sum_const,nsmul_eq_mul] at hl
  exact (not_lt.mpr (total.trans room)) hl

theorem selected_offset (B : Masks m → Readout I) (a : Masks m) (pos : 0 < b)
    (ha : moment B a 2 ≤ 2*b^2) {R : Operator I} (state : State R) :
    accuracy B R a (offset (moment B a 3)) ≤ (1+b)/2 := by
  let A x := (B x).mat
  have h := mode_sym A (fun x => (B x).sym) a
  rw [agreement,moment,moments h 3]
  rw [moment,moments h 2] at ha
  exact div_le_div_of_nonneg_right (add_le_add_right
    (signed_le h state _ _ (oriented _ pos ha)) _) (by norm_num)

theorem selected_bound (B : Masks m → Readout I) (S : Finset (Masks m)) (h : S.Nonempty)
    (pos : 0 < b) (room : (Fintype.card I:ℝ) ≤ S.card * (2*b^2)) :
    ∃ a ∈ S, ∃ s, ∀ R, State R → accuracy B R a s ≤ (1+b)/2 := by
  obtain ⟨a,ha,small⟩ := selected_small B S h room
  exact ⟨a,ha,_,fun _ state => selected_offset B a pos small state⟩

end Knowing.AffineAdvice
