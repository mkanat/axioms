import Knowing.SignChoice

/-! # Pairing the two input polarities gives exactly half of each correct answer -/

noncomputable section
namespace Knowing.Provability
open Finset
open scoped Classical

variable {I X : Type} [Fintype I]

/-- If `d` is false the two correct answers are false, true.
If it is true the answers are exchanged. -/
def hits (f : Bool → Bool) (d : Bool) : ℤ :=
  (if f false = d then 1 else 0) + (if f true = !d then 1 else 0)

theorem flip (f : Bool → Bool) : hits f true = 2 - hits f false := by
  unfold hits
  cases f false <;> cases f true <;> decide

def discrepancy (f : X → I → Bool → Bool) (x : X) (i : I) :=
  hits (f x i) false - 1

omit [Fintype I] in
theorem small (f : X → I → Bool → Bool) (x : X) (i : I) :
    (discrepancy f x i)^2 ≤ 1 := by
  unfold discrepancy hits
  cases f x i false <;> cases f x i true <;> decide

/-- A table of exchange bits, in the same order as the data rows. -/
def table (f : X → I → Bool → Bool) : List X → List (X × Bool)
  | [] => []
  | x :: xs =>
    (x, pick (scores (discrepancy f) xs) (discrepancy f x)) :: table f xs

theorem rows (f : X → I → Bool → Bool) (xs : List X) :
    (table f xs).map Prod.fst = xs := by
  induction xs with
  | nil => rfl
  | cons x xs ih => simp [table,ih]

def correct (f : X → I → Bool → Bool) (i : I) (a : List (X × Bool)) : ℤ :=
  (a.map fun u => hits (f u.1 i) u.2).sum

theorem count (f : X → I → Bool → Bool) (xs : List X) (i : I) :
    correct f i (table f xs) = xs.length + scores (discrepancy f) xs i := by
  induction xs with
  | nil => simp [correct,table,scores]
  | cons x xs ih =>
    unfold correct at *
    simp only [table,scores,List.map_cons,List.sum_cons,ih,List.length_cons,
      Nat.cast_add,Nat.cast_one]
    unfold shift
    cases pick (scores (discrepancy f) xs) (discrepancy f x) <;>
      simp only [flip, Bool.false_eq_true, ↓reduceIte] <;>
      dsimp only [discrepancy] <;> omega

/-- One prescribed table works for all predictors simultaneously. -/
theorem balanced (f : X → I → Bool → Bool) (xs : List X) (i : I) :
    (correct f i (table f xs) - (xs.length : ℤ))^2 ≤
      (xs.length : ℤ) * Fintype.card I := by
  rw [count, add_sub_cancel_left]
  exact bound _ (small f) xs i

/-- Each data row contributes exactly one positive and one negative
answer, including any reserved input rows. -/
theorem one_each (b : Bool) :
    ((if b then 1 else 0) + (if !b then 1 else 0) : ℕ) = 1 := by
  cases b <;> decide

end Knowing.Provability
