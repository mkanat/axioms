import Knowing.AdviceAgreement
import Knowing.SliceAtRoot

/-! # A balanced answer bit with small correlations for a square length marker -/

noncomputable section
namespace Knowing.MarkedOracle
open Finset
open scoped Classical

open Polynomial

variable {K W : Type} [Field K] [Fintype K] {b : ℕ} {χ : K → ℝ}

/-- A sign character from a nonzero binary linear form. -/
structure Character (χ : K → ℝ) : Prop where
  zero : χ 0 = 1
  sub : ∀ a b, χ (a-b) = χ a * χ b
  nontrivial : ∃ c, χ c = -1

omit [Fintype K] in
theorem Character.unit (e : Character χ) (v : K) : (χ v)^2 = 1 := by
  rw [sq,← e.sub,sub_self,e.zero]

theorem Character.cancel (e : Character χ) (a b : K) :
    ∑ v, χ (a*v) * χ (b*v) = if a = b then (Fintype.card K : ℝ) else 0 := by
  by_cases h : a = b
  · subst b
    simp [← sq,e.unit]
  simp only [h, ↓reduceIte]
  obtain ⟨c,hc⟩ := e.nontrivial
  let f (v : K) := χ (a*v) * χ (b*v)
  let t := c / (a-b)
  have eq : ∑ v, f v = ∑ v, - f v := by
    symm
    apply Fintype.sum_equiv (Equiv.subRight t)
    intro v
    change - f v = f (v-t)
    have et : (a-b)*t = c := mul_div_cancel₀ _ (sub_ne_zero.mpr h)
    simp only [f,← e.sub,← sub_mul,mul_sub,et,e.sub,hc,mul_neg_one]
  rw [sum_neg_distrib] at eq
  change ∑ v, f v = 0
  linarith only [eq]

def reply (χ : K → ℝ) (p : W → K[X]) (w : W) (x : K × K × Bool) :=
  (if x.2.2 then -1 else 1) * χ ((p w).eval x.1 * x.2.1)

omit [Fintype K] in
theorem opposite (p : W → K[X]) (w : W) (u v : K) :
    reply χ p w (u,v,true) = -reply χ p w (u,v,false) := by simp [reply]

theorem comparison (e : Character χ) (p : W → K[X]) (w y : W) :
    ∑ x, reply χ p w x * reply χ p y x =
      2 * Fintype.card K *
        ((univ.filter (fun u => (p w).eval u = (p y).eval u)).card : ℝ) := by
  rw [Fintype.sum_prod_type]
  calc
    _ = ∑ u, 2 * (if (p w).eval u = (p y).eval u then (Fintype.card K : ℝ) else 0) := by
      apply sum_congr rfl
      intro u _
      rw [Fintype.sum_prod_type,← e.cancel,mul_sum]
      apply sum_congr rfl
      intro v _
      simp [reply]
      ring
    _ = _ := by
      simp only [← mul_sum,← sum_filter,sum_const,nsmul_eq_mul]
      ring

theorem polynomial_spread (e : Character χ) (p : W → K[X]) (inj : Function.Injective p)
    (deg : ∀ w, (p w).natDegree ≤ b) :
    Spread (reply χ p) (b / (Fintype.card K : ℝ)) := by
  refine ⟨by positivity,?_,?_⟩
  · rintro w ⟨u,v,r⟩
    cases r <;> simp [reply,e.unit]
  intro w y ne
  let S := univ.filter (fun u => (p w).eval u = (p y).eval u)
  have bound : S.card ≤ b := by
    by_contra! h
    apply ne
    apply inj
    apply sub_eq_zero.mp
    apply eq_zero_of_natDegree_lt_card_of_eval_eq_zero' _ S
    · intro u hu
      rw [eval_sub, (mem_filter.mp hu).2,sub_self]
    exact lt_of_le_of_lt ((natDegree_sub_le _ _).trans (max_le (deg w) (deg y))) h
  rw [comparison e]
  simp only [Fintype.card_prod,Fintype.card_bool,Nat.cast_mul,Nat.cast_ofNat]
  have hp : (0:ℝ) < Fintype.card K := Nat.cast_pos.mpr Fintype.card_pos
  calc
    _ ≤ 2 * Fintype.card K * (b : ℝ) :=
      mul_le_mul_of_nonneg_left (Nat.cast_le.mpr bound) (by positivity)
    _ = _ := by field_simp

end Knowing.MarkedOracle
