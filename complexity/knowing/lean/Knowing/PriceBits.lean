import Knowing.PriceTypes

/-! # Prices of partial, arbitrarily weighted matchings -/

noncomputable section
namespace Knowing.Routing
open Finset
open scoped Classical

open Real

variable {I : Type} {u : I → ℝ}

def part (A : Finset (I → Bool)) (i : I) (b : Bool) := A.filter fun x => x i = b

/-- The price applies to all subsets using the same coefficients on
retained entries. No uniformity of those coefficients is assumed. -/
structure Price (u : I → ℝ) where
  value : Finset (I → Bool) → ℝ
  nonneg : ∀ A, A.Nonempty → 0 ≤ value A
  pin : ∀ A i b, (part A i b).Nonempty → value (part A i b) ≤ value A
  copy : ∀ A i, (part A i false).Nonempty → (part A i true).Nonempty →
    ∃ scale, CopyBound scale (u i) (value A) (value (part A i false)) (value (part A i true))

variable (P : Price u) {D : ℝ}

def close (u : I → ℝ) (D : ℝ) (S : Finset I) := S.filter fun i => u i < D

private theorem split_count (A : Finset (I → Bool)) (i : I) :
    A.card = (part A i false).card + (part A i true).card := by
  have h := card_filter_add_card_filter_not (s:=A) (fun x => x i = false)
  simpa [part] using h.symm

private theorem step_bound (hp : 0 < D) (A : Finset (I → Bool)) (i : I)
    {f : ℝ} (hf : 0 ≤ f)
    (ih : ∀ b, ((part A i b).card : ℝ) ≤ f * exp (P.value (part A i b)/D)) :
    (A.card : ℝ) ≤ f * (if u i < D then 2 else 1) * exp (P.value A/D) := by
  rw [split_count A i, Nat.cast_add]
  have one (b) : ((part A i b).card : ℝ) ≤ f * exp (P.value A/D) := by
    by_cases e : (part A i b).Nonempty
    · exact (ih b).trans (mul_le_mul_of_nonneg_left
        (exp_le_exp.mpr (div_le_div_of_nonneg_right (P.pin A i b e) hp.le)) hf)
    · rw [not_nonempty_iff_eq_empty.mp e,card_empty,Nat.cast_zero]
      positivity
  split
  · linarith [one false,one true]
  next hd =>
    rw [mul_one]
    by_cases l : (part A i false).Nonempty
    · by_cases r : (part A i true).Nonempty
      · obtain ⟨_,c⟩ := P.copy A i l r
        refine (add_le_add (ih false) (ih true)).trans ?_
        rw [← mul_add]
        exact mul_le_mul_of_nonneg_left (branch c hp (le_of_not_gt hd)) hf
      · simpa [not_nonempty_iff_eq_empty.mp r] using one false
    · simpa [not_nonempty_iff_eq_empty.mp l] using one true

theorem price_free (hp : 0 < D) (S : Finset I) (A : Finset (I → Bool))
    (fixed : ∀ x ∈ A, ∀ y ∈ A, ∀ i ∉ S, x i = y i) :
    (A.card : ℝ) ≤ 2^(close u D S).card * exp (P.value A/D) := by
  induction S using Finset.induction_on generalizing A with
  | empty =>
    by_cases h : A.Nonempty
    · have size : A.card ≤ 1 := card_le_one.mpr
        fun x hx y hy => funext fun i => fixed x hx y hy i (by simp)
      simp only [close,filter_empty,card_empty,pow_zero,one_mul]
      exact (show (A.card : ℝ) ≤ 1 by exact_mod_cast size).trans
        (one_le_exp_iff.mpr (div_nonneg (P.nonneg _ h) hp.le))
    · simp [not_nonempty_iff_eq_empty.mp h,close,(exp_pos _).le]
  | @insert i S fresh ih =>
    have card : (2:ℝ)^(close u D (insert i S)).card =
        2^(close u D S).card * (if u i < D then 2 else 1) := by
      by_cases z : u i < D
      · simp [close,filter_insert,z,fresh,pow_succ]
      · simp [close,filter_insert,z]
    rw [card]
    apply step_bound P hp A i (by positivity)
    intro b
    apply ih
    intro x hx y hy j hj
    obtain ⟨ax,ex⟩ := mem_filter.mp hx
    obtain ⟨ay,ey⟩ := mem_filter.mp hy
    by_cases eq : j = i
    · subst j
      exact ex.trans ey.symm
    exact fixed _ ax _ ay _ (by simp [eq,hj])

/-- Each bit whose ends are too close can cost one bit in the bound. -/
theorem price_log [Fintype I] (hp : 0 < D) {A : Finset (I → Bool)} (ha : A.Nonempty) :
    D * (log A.card - (close u D univ).card * log 2) ≤ P.value A := by
  have h := price_free P hp univ A (by simp)
  have pos : 0 < (A.card : ℝ) := Nat.cast_pos.mpr (card_pos.mpr ha)
  have t := log_le_log pos h
  rw [log_mul (by positivity) (by positivity), log_pow, log_exp] at t
  rw [mul_comm,← le_div_iff₀ hp]
  linarith

end Knowing.Routing
