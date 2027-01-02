import Reverse.Basic
import Mathlib.Data.Finset.Lattice.Fold

/-! A kernel-computable form of the individual comparison menu for finite certificates. -/
namespace Reverse
open Finset

/-- The sorted list of a difference's two endpoints. -/
def endpoints (v : V) : List ℕ := [v.sum id - v.sup id, v.sup id]

theorem endpoints_eq (v : V) (hv : v.card = 2) : v.sort (· ≤ ·) = endpoints v := by
  have aux (a b : ℕ) (h : a < b) : ({a,b} : V).sort (· ≤ ·) = endpoints {a,b} := by
    rw [sort_insert (· ≤ ·) (by simp [h.le]) (by simp [h.ne])]
    simp [endpoints, sum_pair h.ne, sup_insert, sup_eq_right.mpr h.le]
  obtain ⟨a,b,h,rfl⟩ := card_eq_two.mp hv
  rcases lt_or_gt_of_ne h with h | h
  · exact aux _ _ h
  · rw [pair_comm]; exact aux _ _ h

def pairs (D : Finset V) : Finset Q :=
  (D ×ˢ D).filter fun e => endpoints e.1 < endpoints e.2 ∧ ¬ Disjoint e.1 e.2

theorem questions_eq (D : Finset V) (h : ∀ x ∈ D, x.card = 2) : questions D = pairs D := by
  apply filter_congr
  intro e he
  rw [endpoints_eq _ (h _ (mem_product.mp he).1), endpoints_eq _ (h _ (mem_product.mp he).2)]

end Reverse
