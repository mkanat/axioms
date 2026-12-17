import Knowing.HundredBudget

/-! # The walk columns satisfy homogeneous parity equations for every simple graph -/

noncomputable section
namespace Knowing.Unnamed
open Finset
open scoped Classical

open GraphCode.Parity Matrix
variable {V : Type} [Fintype V] {A : Matrix V V F}

def act (A : Matrix V V F) (x : V → F) : V → F := fun i => ∑ j, A i j * x j

def walk (A : Matrix V V F) : ℕ → V → F
  | 0 => fun _ => 1
  | i+1 => act A (walk A i)

theorem bilinear_alt (h : Simple A) : Simple (fun x y => dot x (act A y)) := by
  let B : Matrix V (V → F) F := Matrix.of fun i x => x i
  have eq : (fun x y => dot x (act A y)) = (Bᵀ * A * B : Matrix _ _ _) := by
    rw [Matrix.mul_assoc]
    funext x y
    simp only [Matrix.mul_apply,transpose_apply,B,of_apply,dot,act]
    exact sum_congr rfl fun _ _ => mul_comm _ _
  rw [eq]
  exact h.congr B

theorem diagonal (x : V → F) : dot x x = dot (fun _ => 1) x :=
  sum_congr rfl fun i _ => (show ∀ a : F, a*a = a*1 by decide) (x i)

theorem walk_constraints (h : Simple A) (j : ℕ) :
    ∀ i, i ≤ j+1 → dot (walk A i) (walk A (j+1)) = 0 := by
  have b := bilinear_alt h
  induction j with
  | zero =>
    intro i le
    have z : dot (walk A 0) (walk A 1) = 0 := b.diag (walk A 0)
    rcases (show i=0 ∨ i=1 by omega) with rfl|rfl
    · exact z
    rw [diagonal]
    exact z
  | succ j ih =>
    have p (i : ℕ) (le : i ≤ j+1) : dot (walk A i) (walk A (j+2)) = 0 := by
      rcases le.eq_or_lt with rfl|lt
      · exact b.diag (walk A _)
      exact (b.symm (walk A i) (walk A (j+1))).trans
        ((dot_swap _ _).trans (ih (i+1) (by omega)))
    intro i le
    rcases le.eq_or_lt with rfl|lt
    · rw [diagonal]
      exact p 0 (by omega)
    exact p i (by omega)

theorem walk_mem (h : Simple A) (j : ℕ) :
    walk A (j+1) ∈ fiber (fun v (i : Fin (j+1)) => walk A i.val v) 0 :=
  mem_filter.mpr ⟨mem_univ _, funext fun i => walk_constraints h j i.val i.isLt.le⟩

end Knowing.Unnamed
