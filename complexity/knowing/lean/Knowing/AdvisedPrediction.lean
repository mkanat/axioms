import Knowing.AdviceProbes

/-! # A single list bound accounting for the advice and the queries -/

noncomputable section
namespace Knowing.MarkedOracle
open Finset
open scoped Classical

namespace Advice
open Matrix

variable {W I X : Type} [Fintype W] [Fintype I] [Fintype X] [Nonempty X]
    {f : W → X → ℝ} {ρ e : ℝ}

/-- The sign of the correct answer is f. The term E bounds the difference
between success probabilities with the mark present and absent. -/
theorem predicted (d : Spread f ρ) (P : Matrix W I ℝ) (unit : ∀ w, ∑ i, (P w i)^2 = 1)
    (A : X → Matrix I I ℝ) (sym : ∀ x, (A x)ᵀ = A x)
    (ok : ∀ x, shrink (A x)) (pos : 0 < e) (small : ρ < e^2)
    (E : W → X → ℝ) {b : ℝ} (cost : ∀ x, ∑ w, |E w x| ≤ b)
    (wins : ∀ w, 2*e * Fintype.card X ≤
      (∑ x, f w x * readout P (A x) w) + 2 * ∑ x, |E w x|) :
    (Fintype.card W:ℝ) ≤ Fintype.card I / (e^2 - ρ) + 2*b/e := by
  let L := univ.filter (fun w => e * Fintype.card X ≤
    ∑ x, f w x * readout P (A x) w)
  have light : (L.card:ℝ) ≤ Fintype.card I / (e^2 - ρ) := by
    let Q : Matrix L I ℝ := Matrix.of fun w i => P w.val i
    have spread : Spread (fun (w : L) x => f w.val x) ρ := by
      exact ⟨d.nonneg,fun w => d.unit w.val,
        fun w v ne => d.cross w.val v.val (fun eq => ne (Subtype.ext eq))⟩
    have h := count spread Q (fun w => unit w.val) A sym ok pos.le
      (fun w => (mem_filter.mp w.property).2)
    rw [Fintype.card_coe] at h
    exact (le_div_iff₀ (sub_pos.mpr small)).mpr ((mul_comm ..).trans_le h)
  have each (w) (hw : w ∈ Lᶜ) :
      e * Fintype.card X ≤ 2 * ∑ x, |E w x| := by
    have missed := mem_compl.mp hw
    simp only [L,mem_filter,mem_univ,true_and,not_le] at missed
    linarith only [wins w,missed]
  have total : ∑ w ∈ Lᶜ, ∑ x, |E w x| ≤ (Fintype.card X : ℝ)*b := by
    rw [sum_comm]
    apply (sum_le_sum (s:=univ) fun x _ =>
      (sum_le_sum_of_subset_of_nonneg (subset_univ (Lᶜ : Finset W))
        (fun w _ _ => abs_nonneg (E w x))).trans (cost x)).trans_eq
    simp
  have heavy : ((Lᶜ : Finset W).card:ℝ) ≤ 2*b/e := by
    have h := sum_le_sum each
    rw [sum_const,nsmul_eq_mul,←mul_sum] at h
    apply (le_div_iff₀ pos).mpr
    apply le_of_mul_le_mul_right _ (Nat.cast_pos.mpr Fintype.card_pos : (0:ℝ)<Fintype.card X)
    linarith only [h,total]
  have eq : (Fintype.card W:ℝ) = L.card + ((Lᶜ : Finset W).card:ℝ) := by
    exact_mod_cast (card_add_card_compl L).symm
  exact eq.trans_le (add_le_add light heavy)

end Advice

end Knowing.MarkedOracle
