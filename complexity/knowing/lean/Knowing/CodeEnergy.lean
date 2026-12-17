import Mathlib.Basic.Real.Basic
import Mathlib.Algebra.Order.BigOperators.Ring.Finset
import Mathlib.Data.Fintype.BigOperators
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring

/-! # Predictability from one compressed string -/

noncomputable section
namespace Knowing.RandomCode
open Finset
open scoped Classical

variable {D I : Type} [Fintype I]

def sign (b : Bool) : ℝ := if b then 1 else -1

def excess (g : D → I → Bool) (s : Finset D) (i : I) :=
  |∑ x ∈ s, sign (g x i)|

theorem sign_abs (b : Bool) : |sign b| = 1 := by cases b <;> simp [sign]

omit [Fintype I] in
theorem excess_le (g : D → I → Bool) (s : Finset D) (i : I) :
    excess g s i ≤ s.card := by
  apply (abs_sum_le_sum_abs _ _).trans
  simp [sign_abs]

/-- Each source point has few neighbors on which correlation might be high.
The space D may include all the random coins, with repetitions of a payload. -/
structure Spread [Fintype D] (g : D → I → Bool) (ε B : ℝ) where
  close : D → D → Prop
  few : ∀ x, ((univ.filter (close x)).card : ℝ) ≤ B
  small : ∀ x y, ¬close x y →
    ∑ i, sign (g x i) * sign (g y i) ≤ (Fintype.card I : ℝ) * ε
  nonneg : 0 ≤ ε
  bound : 0 ≤ B

variable [Fintype D] {g : D → I → Bool} {ε B : ℝ}

theorem Spread.row (h : Spread g ε B) (s : Finset D) (x : D) :
    ∑ y ∈ s, ∑ i, sign (g x i) * sign (g y i) ≤
      (Fintype.card I : ℝ) * (s.card * ε + B) := by
  let m : ℝ := Fintype.card I
  have hm : 0 ≤ m := Nat.cast_nonneg _
  have pt (y : D) : ∑ i, sign (g x i) * sign (g y i) ≤
      m * ε + (if h.close x y then m else 0) := by
    split
    · have a : ∑ i, sign (g x i) * sign (g y i) ≤ ∑ _i : I, (1 : ℝ) := by
        refine sum_le_sum fun i _ => ?_
        cases g x i <;> cases g y i <;> norm_num [sign]
      have b : ∑ _i : I, (1:ℝ) = m := by simp [m]
      exact (a.trans_eq b).trans (le_add_of_nonneg_left (mul_nonneg hm h.nonneg))
    · next far => exact (h.small x y far).trans (le_add_of_nonneg_right le_rfl)
  have cnt : ((s.filter (h.close x)).card : ℝ) ≤ B :=
    le_trans (Nat.cast_le.mpr (card_le_card (filter_subset_filter _ (subset_univ s)))) (h.few x)
  refine (sum_le_sum fun y _ => pt y).trans ?_
  rw [sum_add_distrib,← sum_filter,sum_const,sum_const,nsmul_eq_mul,nsmul_eq_mul]
  change _ ≤ m * _
  linarith only [mul_le_mul_of_nonneg_right cnt hm]

theorem Spread.energy (h : Spread g ε B) (s : Finset D) :
    ∑ i, excess g s i ^ 2 ≤
      (s.card : ℝ) * (Fintype.card I * (s.card * ε + B)) := by
  have eq (i : I) : excess g s i ^ 2 =
      ∑ x ∈ s, ∑ y ∈ s, sign (g x i) * sign (g y i) := by
    rw [excess,sq_abs,pow_two,sum_mul]
    simp_rw [mul_sum]
  simp_rw [eq]
  rw [sum_comm]
  apply le_trans _ ((sum_const (s:=s) _).trans (nsmul_eq_mul ..)).le
  refine sum_le_sum fun x _ => ?_
  rw [sum_comm]
  exact h.row s x

theorem Spread.one (h : Spread g ε B) (s : Finset D) (a : ℝ) :
    2*a * ∑ i, excess g s i ≤
      (Fintype.card I : ℝ) * ((a^2+ε) * s.card + B) := by
  by_cases emp : s = ∅
  · subst s
    have hB := h.bound
    simp [excess]
    positivity
  have pos : (0:ℝ) < s.card := Nat.cast_pos.mpr (card_pos.mpr (ne_empty_iff_nonempty.mp emp))
  have t := sum_le_sum (s:=univ) fun i _ =>
    show 2*a*s.card * excess g s i ≤ excess g s i ^ 2 + (a*s.card)^2 by
      nlinarith only [sq_nonneg (excess g s i - a*s.card)]
  rw [sum_add_distrib,sum_const,card_univ,nsmul_eq_mul,← mul_sum] at t
  apply le_of_mul_le_mul_left _ pos
  linarith only [t,h.energy s]

end Knowing.RandomCode
