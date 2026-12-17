import Knowing.Switching
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

/-! # A single answer table balanced against many deterministic predictors -/

noncomputable section
namespace Knowing.Provability
open Finset
open scoped Classical

variable {I X : Type} [Fintype I]

/-- Sum of squared discrepancies, one for each predictor. -/
def energy (z : I → ℤ) : ℤ := ∑ i, (z i)^2

def shift (z c : I → ℤ) (b : Bool) : I → ℤ :=
  fun i => if b then z i - c i else z i + c i

def pick (z c : I → ℤ) : Bool :=
  decide (energy (shift z c true) < energy (shift z c false))

theorem step (z c : I → ℤ) (unit : ∀ i, (c i)^2 ≤ 1) :
    energy (shift z c (pick z c)) ≤ energy z + Fintype.card I := by
  have both : energy (shift z c true) + energy (shift z c false) =
      2 * (energy z + energy c) := by
    unfold energy
    rw [← sum_add_distrib,← sum_add_distrib,mul_sum]
    apply sum_congr rfl
    intro i _
    simp only [shift, Bool.false_eq_true, ↓reduceIte]
    ring
  have h : energy c ≤ Fintype.card I := by
    simpa [energy] using sum_le_sum (s := univ) (fun i _ => unit i)
  unfold pick
  by_cases t : energy (shift z c true) < energy (shift z c false)
  · rw [decide_eq_true t]
    omega
  · rw [decide_eq_false t]
    omega

/-- Given one entry from each of two opposite rows, build all remaining
rows first and use the sign with lower energy. -/
def scores (c : X → I → ℤ) : List X → I → ℤ
  | [] => fun _ => 0
  | x :: rest =>
    let z := scores c rest
    shift z (c x) (pick z (c x))

theorem total (c : X → I → ℤ) (unit : ∀ x i, (c x i)^2 ≤ 1) (xs : List X) :
    energy (scores c xs) ≤ (xs.length : ℤ) * Fintype.card I := by
  induction xs with
  | nil => simp [energy,scores]
  | cons x tail ih =>
    apply (step (scores c tail) (c x) (unit x)).trans
    simp only [List.length_cons, Nat.cast_add, Nat.cast_one, add_mul, one_mul]
    omega

theorem bound (c : X → I → ℤ) (unit : ∀ x i, (c x i)^2 ≤ 1) (xs : List X) (i : I) :
    (scores c xs i)^2 ≤ (xs.length : ℤ) * Fintype.card I := by
  apply le_trans _ (total c unit xs)
  exact single_le_sum (f := fun j => (scores c xs j)^2)
    (fun j _ => sq_nonneg _) (mem_univ i)

end Knowing.Provability
