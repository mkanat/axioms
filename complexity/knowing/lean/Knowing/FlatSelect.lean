import Knowing.FlatTrials

/-! # Fixing one schedule for many different shifts -/

noncomputable section
namespace Knowing.Routing
open Finset
open scoped Classical

variable {T W X : Type} [Fintype T] [Fintype W] [Fintype X]

/-- All settings use one schedule. Each retained setting can still pick
a different collection of input masks. -/
theorem common [Nonempty X] [Nonempty W] (P : T → X → W → Prop)
    (dense : ∀ t x, 3 * Fintype.card W ≤ 4 * (univ.filter (P t x)).card) :
    ∃ w, ∃ U : Finset T, Fintype.card T ≤ 2 * U.card ∧
      ∀ t ∈ U, Fintype.card X ≤ 2 * (univ.filter fun x => P t x w).card := by
  let good w t := (univ.filter fun x => P t x w).card
  let sets w := univ.filter fun t => Fintype.card X ≤ 2 * good w t
  obtain ⟨w,_,best⟩ := univ.exists_max_image (fun w => ∑ t, good w t) univ_nonempty
  have bound (t : T) :
      Fintype.card W * (3 * Fintype.card X) ≤ 4 * ∑ v, good v t := by
    have h := sum_le_sum (s:=univ) fun x _ => dense t x
    rw [sum_const,card_univ,smul_eq_mul,← mul_sum] at h
    simp only [good,card_filter] at h ⊢
    rw [sum_comm]
    exact (le_of_eq (by ring : Fintype.card W * (3 * Fintype.card X) =
      Fintype.card X * (3 * Fintype.card W))).trans h
  have total : 3 * Fintype.card T * Fintype.card X ≤ 4 * ∑ t, good w t := by
    apply Nat.le_of_mul_le_mul_left _ (Fintype.card_pos (α:=W))
    have low := sum_le_sum (s:=univ) fun t _ => bound t
    rw [sum_const,card_univ,smul_eq_mul,← mul_sum,sum_comm] at low
    have high : ∑ v, ∑ t, good v t ≤ Fintype.card W * ∑ t, good w t := by
      simpa using sum_le_card_nsmul univ _ _ best
    have joined := low.trans (Nat.mul_le_mul_left 4 high)
    linarith
  have per (t) : 2 * good w t ≤ Fintype.card X +
      Fintype.card X * (if Fintype.card X ≤ 2 * good w t then 1 else 0) := by
    have le : good w t ≤ Fintype.card X := (card_filter_le ..).trans card_univ.le
    split <;> omega
  have upper := sum_le_sum (s:=univ) fun t _ => per t
  rw [← mul_sum,sum_add_distrib,sum_const,card_univ,smul_eq_mul,← mul_sum,
    ← card_filter] at upper
  refine ⟨w,sets w,?_,fun _ ht => (mem_filter.mp ht).2⟩
  apply Nat.le_of_mul_le_mul_right _ (Fintype.card_pos (α:=X))
  unfold sets
  linarith


variable {B : Type} [Fintype B]

omit [Fintype X] in
/-- Each point has many distinct masks that work. Average over masks,
then fix just one of them for all surviving points. -/
theorem pin_mask [Nonempty B] (works : T → B → Prop)
    (A : Finset X) (m : T → X → B)
    (inj : ∀ t, Function.Injective (m t)) (passes : ∀ t x, x ∈ A → works t (m t x)) :
    ∃ b, Fintype.card T * A.card ≤
      Fintype.card B * (univ.filter fun t => works t b).card := by
  let h b := (univ.filter fun t => works t b).card
  have each t : A.card ≤ (univ.filter (works t)).card :=
    card_le_card_of_injOn (m t) (fun x hx => mem_filter.mpr ⟨mem_univ _,passes t x hx⟩)
      (inj t).injOn
  obtain ⟨b,_,best⟩ := univ.exists_max_image h univ_nonempty
  refine ⟨b,?_⟩
  have ub : ∑ b, h b ≤ Fintype.card B * h b := by
    simpa using sum_le_card_nsmul univ _ _ best
  have lb := sum_le_sum (s:=univ) fun t _ => each t
  rw [sum_const,card_univ,smul_eq_mul] at lb
  refine lb.trans (le_trans (le_of_eq ?_) ub)
  simp only [h,card_filter]
  rw [sum_comm]

end Knowing.Routing
