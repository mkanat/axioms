import Knowing.MaskMoments
import Mathlib.Basic.Real.Basic
import Mathlib.Algebra.Order.BigOperators.Ring.Finset

/-! # Keeping many subproducts with small prime-power discrepancies -/

noncomputable section
namespace Knowing.Unnamed
open Finset
open scoped Classical

namespace FactorMasks

variable {I : Type} [Fintype I] [DecidableEq I]
variable {Q : Type} [Fintype Q]

def error (e : I → ℝ) (s : Finset I) (x : Finset I) : ℝ :=
  ∑ i ∈ s, if i ∈ x then e i else -e i

open scoped symmDiff in
omit [Fintype I] in
theorem pair (e : I → ℝ) (s : Finset I) {i : I} (hi : i ∉ s) (x : Finset I) :
    (error e (insert i s) x)^2 + (error e (insert i s) (Deform.flip {i} x))^2 =
      2*(error e s x)^2 + 2*(e i)^2 := by
  have eq : error e s (Deform.flip {i} x) = error e s x := by
    apply sum_congr rfl
    intro j hj
    have ne : j ≠ i := by rintro rfl; contradiction
    simp [Deform.flip,Finset.mem_symmDiff,ne]
  rw [show error e (insert i s) x = (if i ∈ x then e i else -e i) +
        error e s x from sum_insert hi,
      show error e (insert i s) (Deform.flip {i} x) =
        (if i ∈ Deform.flip {i} x then e i else -e i) +
        error e s (Deform.flip {i} x) from sum_insert hi,eq]
  by_cases h : i ∈ x <;> simp [Deform.flip,Finset.mem_symmDiff,h] <;> ring

theorem second (e : I → ℝ) (s : Finset I) :
    ∑ x, (error e s x)^2 = (2:ℝ)^Fintype.card I * ∑ i ∈ s, (e i)^2 := by
  induction s using Finset.induction_on with
  | empty => simp [error]
  | @insert i s hi ih =>
    have shift : ∑ x, (error e (insert i s) (Deform.flip {i} x))^2 =
        ∑ x, (error e (insert i s) x)^2 :=
      Equiv.sum_comp (Deform.flip {i}) (fun x => (error e (insert i s) x)^2)
    have t := sum_congr (s₁ := univ) rfl (fun x _ => pair e s hi x)
    simp only [sum_add_distrib,← mul_sum, shift, ih, sum_const, card_univ,
      Fintype.card_finset, nsmul_eq_mul, Nat.cast_pow, Nat.cast_ofNat] at t
    rw [sum_insert hi]
    linarith

theorem mean (e : I → ℝ) {b : ℝ} (pos : 0 ≤ b) (sq : ∑ i, (e i)^2 ≤ b^2) :
    ∑ x, |error e univ x| ≤ (2:ℝ)^Fintype.card I * b := by
  have h := sum_mul_sq_le_sq_mul_sq (univ : Finset (Finset I)) (fun _ => (1:ℝ))
    (fun x => |error e univ x|)
  simp only [one_mul,one_pow,sum_const,card_univ,Fintype.card_finset,nsmul_eq_mul,
    Nat.cast_pow,Nat.cast_ofNat,mul_one,sq_abs,second] at h
  apply le_of_sq_le_sq _ (by positivity)
  rw [mul_pow,pow_two ((2:ℝ)^Fintype.card I),mul_assoc]
  exact h.trans (mul_le_mul_of_nonneg_left
    (mul_le_mul_of_nonneg_left sq (by positivity)) (by positivity))

def cost (e : Q → I → ℝ) (w : Q → ℝ) (x : Finset I) : ℝ :=
  ∑ q, w q * |error (e q) univ x|

theorem pack {T : Type} [Fintype T] (e : Q → I → ℝ) (w b : Q → ℝ)
    (hw : ∀ q, 0 ≤ w q) (hb : ∀ q, 0 ≤ b q)
    (sq : ∀ q, ∑ i, (e q i)^2 ≤ (b q)^2)
    (A : ℝ) (pos : 0 < A) (budget : ∑ q, w q * b q ≤ A)
    (label : Finset I → T)
    (inj : ∀ x y, cost e w x ≤ 2*A → cost e w y ≤ 2*A → label x = label y → x = y) :
    2^Fintype.card I ≤ 2 * Fintype.card T := by
  let S := univ.filter fun x => cost e w x ≤ 2*A
  have total : ∑ x, cost e w x ≤ (2:ℝ)^Fintype.card I * A := by
    unfold cost
    rw [sum_comm]
    apply le_trans _ (mul_le_mul_of_nonneg_left budget (by positivity))
    rw [mul_sum]
    refine sum_le_sum fun q _ => ?_
    rw [← mul_sum,mul_left_comm]
    exact mul_le_mul_of_nonneg_left (mean (e q) (hb q) (sq q)) (hw q)
  have fit : S.card ≤ Fintype.card T := by
    rw [← card_univ]
    apply card_le_card_of_injOn label fun _ _ => mem_univ _
    intro x hx y hy h
    exact inj x y (mem_filter.mp hx).2 (mem_filter.mp hy).2 h
  have point (x : Finset I) : 2*A ≤ cost e w x + (if cost e w x ≤ 2*A then 2*A else 0) := by
    split
    · have : 0 ≤ cost e w x := sum_nonneg fun q _ => mul_nonneg (hw q) (abs_nonneg _)
      linarith
    · linarith
  have t := sum_le_sum (s:=univ) fun x _ => point x
  rw [sum_add_distrib,← sum_filter,sum_const,sum_const,card_univ,
    Fintype.card_finset,nsmul_eq_mul,nsmul_eq_mul,Nat.cast_pow,Nat.cast_ofNat] at t
  change _ ≤ _ + (S.card : ℝ)*(2*A) at t
  have h : (2:ℝ)^Fintype.card I ≤ 2 * S.card := by
    apply le_of_mul_le_mul_right _ pos
    linarith
  exact (show 2^Fintype.card I ≤ 2*S.card by exact_mod_cast h).trans (Nat.mul_le_mul_left _ fit)

end FactorMasks

end Knowing.Unnamed
