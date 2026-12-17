import Knowing.CutBound

/-! # The staircase construction with one crossing rectangle at each split -/

noncomputable section
namespace Knowing.Comparison
open Finset
open scoped Classical

abbrev Names := Finset (List Bool)

def intersects (U V : Names) := ∃ a ∈ U, a ∈ V

structure Stair (q k n : ℕ) where
  row : ℕ → Names
  col : ℕ → Names
  price : ∀ i < n, (row i).card ≤ q
  size : ∀ j < n, (col j).card ≤ k
  spec : ∀ i < n, ∀ j < n, intersects (row i) (col j) ↔ i < j

namespace Stair

variable {q k m n : ℕ}

def base (q k : ℕ) : Stair q k 1 where
  row _ := ∅
  col _ := ∅
  price := by simp
  size := by simp
  spec := by simp [intersects]

def tag (b : Bool) (U : Names) := U.image (List.cons b)

theorem tag_size (b : Bool) (U : Names) : (tag b U).card ≤ U.card := card_image_le

def join (l : Stair q (k+1) m) (r : Stair (q+1) k n) : Stair (q+1) (k+1) (m+n) where
  row i := if i < m then insert [] (tag false (l.row i)) else tag true (r.row (i-m))
  col j := if j < m then tag false (l.col j) else insert [] (tag true (r.col (j-m)))
  price i hi := by
    split
    · next h =>
      exact (card_insert_le ..).trans (Nat.succ_le_succ ((tag_size ..).trans (l.price i h)))
    exact (tag_size ..).trans (r.price (i-m) (by omega))
  size j hj := by
    split
    · next h => exact (tag_size ..).trans (l.size j h)
    exact (card_insert_le ..).trans
      (Nat.succ_le_succ ((tag_size ..).trans (r.size (j-m) (by omega))))
  spec i hi j hj := by
    split <;> split
    · next a b =>
      rw [← l.spec i a j b]
      simp [intersects,tag]
    · exact iff_of_true ⟨[],mem_insert_self ..,mem_insert_self ..⟩ (by omega)
    · simp [intersects,tag]
      omega
    · rw [show i < j ↔ i-m < j-m by omega,
        ← r.spec (i-m) (by omega) (j-m) (by omega)]
      simp [intersects,tag]

def build (q k : ℕ) : Stair q k ((q+k).choose q) := by
  induction q generalizing k with
  | zero => simpa using base 0 k
  | succ q ih =>
    induction k with
    | zero => simpa using base (q+1) 0
    | succ k smaller =>
      rw [show q+1+(k+1) = (q+k+1)+1 by omega,Nat.choose_succ_succ]
      rw [show q+1+k = q+k+1 by omega] at smaller
      exact join (ih (k+1)) smaller

theorem parallel (r : Stair q k n) : catalog r.col [q] (range n) := by
  intro i hi
  cases i with
  | zero => exact ⟨∅,by simp, fun _ _ _ _ _ _ _ => iff_of_true (by omega) (by omega)⟩
  | succ i =>
    have lt : i < n := by rw [mem_range] at hi; omega
    refine ⟨r.row i,r.price i lt,fun T sub same x hx y hy => ?_⟩
    change i < x ↔ i < y
    rw [← r.spec i lt x (mem_range.mp (sub hx)),← r.spec i lt y (mem_range.mp (sub hy))]
    exact ⟨fun ⟨a,ha,yes⟩ => ⟨a,ha,(same a ha x hx y hy).mp yes⟩,
      fun ⟨a,ha,yes⟩ => ⟨a,ha,(same a ha x hx y hy).mpr yes⟩⟩

end Stair

end Knowing.Comparison
