import Knowing.OnlinePhases

/-! # One book for a forward sweep and its backward sweep -/

noncomputable section
namespace Knowing.SparseQueries
open Finset
open scoped Classical

open MarkedOracle MarkedOracle.Hybrid

variable {J R C : Type} [Fintype J] [Fintype R] [Fintype C]
    [DecidableEq R] [DecidableEq C]
    {L : Locations J R C} {H : ℝ} {n : ℕ} {g : ℕ → Gate J}
    {x : Word R C} {v u w h : States J}

def mirror (n t : ℕ) := 2*n-1-t

def joined (n : ℕ) (v h : States J) (s : ℕ) :=
  if s < n then v s else h (mirror n s)

def phases (L : Locations J R C) (x : Word R C) (_ : ℕ) := signAt x ∘ L

def first (L : Locations J R C) (H : ℝ) (n : ℕ) (x : Word R C) (v h : States J) :=
  observed L H x (joined n v h)

def second (L : Locations J R C) (H : ℝ) (n : ℕ) (x : Word R C) (v h : States J) (t : ℕ) :=
  first L H n x v h (mirror n t)

def lastTable (L : Locations J R C) (H : ℝ) (n : ℕ) (x : Word R C)
    (v h : States J) (_ : ℕ) :=
  learned x (seen (weightsFor L H (joined n v h)) (2*n)) ∘ L

theorem split_sum (f : ℕ → ℝ) (n : ℕ) :
    (∑ s ∈ range (2*n), f s) = (∑ s ∈ range n, f s) + ∑ s ∈ range n, f (mirror n s) := by
  rw [two_mul,sum_range_add,← sum_range_reflect (fun i => f (n+i)) n]
  refine congrArg (_ + ·) (sum_congr rfl fun s hs => ?_)
  have := mem_range.mp hs
  exact congrArg f (by unfold mirror; omega)

omit [Fintype J] [Fintype R] [Fintype C] [DecidableEq R] [DecidableEq C] in
theorem joined_mirror (n s : ℕ) (lt : s < n) (v h : States J) :
    joined n v h (mirror n s) = h s := by
  simp only [joined,mirror,show ¬2*n-1-s < n by omega,ite_false,
    show 2*n-1-(2*n-1-s) = s by omega]

theorem joined_book (L : Locations J R C) (H : ℝ) (n : ℕ) (x : Word R C) (v h : States J) :
    ∑ i, book (weightsFor L H (joined n v h)) (2*n) i (x i) =
    H * (lost n (phases L x) (first L H n x v h) v +
         lost n (phases L x) (second L H n x v h) h) := by
  rw [single_book,lost,split_sum]
  congr 1
  apply congrArg₂ (· + ·)
  · apply sum_congr rfl
    intro s hs
    rw [show joined n v h s = v s by simp [joined,mem_range.mp hs]]
    rfl
  apply sum_congr rfl
  intro s hs
  rw [joined_mirror n s (mem_range.mp hs)]
  rfl

omit [Fintype R] in
theorem both_missing (hH : 0 ≤ H) (x : Word R C) (v h : States J) :
    ∀ t < n, ∀ j, phases L x t j ≠ lastTable L H n x v h t j →
      phases L x t j ≠ first L H n x v h t j ∧ phases L x t j ≠ second L H n x v h t j := by
  intro t lt j diff
  have pos : ∀ s < 2*n, ∀ i c, 0 ≤ weightsFor L H (joined n v h) s i c :=
    fun _ _ => alloc_pos hH _ _
  have aux (s : ℕ) (le : s+1 ≤ 2*n) : phases L x t j ≠ first L H n x v h s j :=
    missing_at (seen_mono pos le) (L j) diff
  exact ⟨aux t (by omega),aux (mirror n t) (by unfold mirror; omega)⟩

end Knowing.SparseQueries
