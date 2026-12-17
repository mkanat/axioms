import Knowing.CircuitBanks

/-! # Pairwise row correlations bound the size of a common neighborhood -/

noncomputable section
namespace Knowing.CircuitBanks
open Finset Knowing.CliqueBits
open scoped Classical

variable {X : Type} {s u : ℕ}
def dotOn (M : X → X → ℤ) (C : Finset X) (x y : X) :=
  ∑ j ∈ C, M x j * M y j

def energy (M : X → X → ℤ) (C W : Finset X) :=
  ∑ j ∈ C, (∑ x ∈ W, M x j)^2

theorem energy_sum (M : X → X → ℤ) (C W : Finset X) :
    energy M C W = ∑ x ∈ W, ∑ y ∈ W, dotOn M C x y := by
  unfold energy dotOn
  simp_rw [pow_two,sum_mul,mul_sum]
  rw [sum_comm]
  exact sum_congr rfl fun _ _ => sum_comm

theorem full_columns {C W D : Finset X} {M : X → X → ℤ}
    (sub : D ⊆ C) (full : ∀ x ∈ W, ∀ j ∈ D, M x j = 1) :
    (D.card : ℤ) * W.card^2 ≤ energy M C W := by
  have each (j : X) (hj : j ∈ D) : (∑ x ∈ W, M x j) = W.card := by
    rw [sum_congr (g:=fun _ => (1:ℤ)) rfl (fun x hx => full x hx _ hj)]
    simp
  have total : (∑ j ∈ D, (∑ x ∈ W, M x j)^2) = (D.card : ℤ)*W.card^2 := by
    rw [sum_congr (g:=fun _ => (W.card:ℤ)^2) rfl (fun j hj => congrArg (· ^ 2) (each j hj))]
    simp
  rw [← total]
  exact sum_le_sum_of_subset_of_nonneg sub (fun _ _ _ => sq_nonneg _)

theorem upper_energy {C W : Finset X} {M : X → X → ℤ}
    (diag : ∀ x ∈ W, dotOn M C x x = C.card)
    (cross : ∀ x ∈ W, ∀ y ∈ W, x ≠ y → 8*dotOn M C x y ≤ s) :
    8 * energy M C W ≤ (W.card:ℤ) * (8*C.card + (W.card:ℤ)*s) := by
  rw [energy_sum,mul_sum]
  have row (x) (hx : x ∈ W) :
      8 * ∑ y ∈ W, dotOn M C x y ≤ 8*C.card + (W.card:ℤ)*s := by
    rw [mul_sum]
    calc
      _ ≤ ∑ y ∈ W, ((if x = y then (8:ℤ)*C.card else 0) + s) := by
        refine sum_le_sum fun y hy => ?_
        by_cases eq : x = y
        · subst y
          simp [diag _ hx]
        simpa [eq] using cross _ hx _ hy eq
      _ = _ := by simp [sum_add_distrib,hx]
  exact (sum_le_sum row).trans (by simp)


theorem few_rows {C W D : Finset X} {M : X → X → ℤ}
    (pos : 0 < s) (width : C.card ≤ u*s) (big : s ≤ 4*D.card)
    (sub : D ⊆ C) (full : ∀ x ∈ W, ∀ j ∈ D, M x j = 1)
    (diag : ∀ x ∈ W, dotOn M C x x = C.card)
    (cross : ∀ x ∈ W, ∀ y ∈ W, x ≠ y → 8*dotOn M C x y ≤ s) :
    W.card ≤ 8*u := by
  rcases Nat.eq_zero_or_pos W.card with eq|many
  · omega
  have lower := full_columns sub full
  have upper := upper_energy diag cross
  have large : (s:ℤ) ≤ 4*D.card := by exact_mod_cast big
  have room : (C.card:ℤ) ≤ u*(s:ℤ) := by exact_mod_cast width
  have h : (W.card:ℤ) * (W.card*s) ≤ (8*u:ℤ) * (W.card*s) := by
    nlinarith [mul_le_mul_of_nonneg_right large (sq_nonneg (W.card:ℤ)),
      mul_le_mul_of_nonneg_right room (Int.natCast_nonneg W.card)]
  have end' := le_of_mul_le_mul_right h (by positivity)
  exact_mod_cast end'

end Knowing.CircuitBanks
