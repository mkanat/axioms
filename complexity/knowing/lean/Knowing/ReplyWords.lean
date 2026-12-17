import Knowing.ParallelView

/-! # The parallel table of all possible sparse reply words -/

noncomputable section
namespace Knowing.Capacity
open Finset
open scoped Classical

def words (q k : ℕ) := (univ : Finset (Finset (Fin q))).filter fun s => s.card ≤ k

theorem word_count (q k : ℕ) : (words q k).card = layer q k := by
  let W : ℕ → Finset (Finset (Fin q)) := fun i => powersetCard i univ
  have all : words q k = (range (k+1)).biUnion W := by
    ext s
    simp [words,W]
  have disj : Set.PairwiseDisjoint ↑(range (k+1)) W := by
    intro i _ j _ diff
    exact disjoint_left.mpr fun _ h m => diff
      ((mem_powersetCard.mp h).2.symm.trans (mem_powersetCard.mp m).2)
  rw [all,card_biUnion disj]
  simp [W,card_powersetCard,layer]

theorem word_space (q k : ℕ) : layer q k ≤ 2^q := by
  rw [← word_count]
  exact (card_le_univ _).trans_eq (by simp)

theorem word_exact {q k : ℕ} (ok : q ≤ k) : layer q k = 2^q := by
  have f : words q k = univ := eq_univ_of_forall fun S =>
    mem_filter.mpr ⟨mem_univ _,(card_le_univ _).trans (by simpa using ok)⟩
  rw [← word_count,f]
  simp

theorem raw_table (q k : ℕ) : Printed q k (layer q k) := by
  refine ⟨Fin q,↥(words q k),inferInstance,fun p => p.val,?_,fun i =>
    (mem_filter.mp i.property).2,fun f => ?_⟩
  · rw [Fintype.card_coe,word_count]
  refine ⟨some,fun i j a h m => Option.some.inj (h.trans m.symm),
    fun S => if h : S ∈ words q k then f ⟨S,h⟩ else false,fun i => ?_⟩
  have eq : view univ some i.val = i.val := by ext; simp [view,yes]
  simp only [eq,dite_eq_left i.property]

theorem price_upper (q k : ℕ) : effort q k ≤ 2^q * bits k := by
  have le : (∑ j ∈ range k, q.choose (j+1)) ≤ 2^q := by
    apply le_trans _ (word_space q k)
    rw [layer,sum_range_succ']
    exact Nat.le_add_right ..
  rw [effort]
  apply le_trans _ (Nat.mul_le_mul_right _ le)
  rw [sum_mul]
  exact sum_le_sum fun i _ => (mul_comm ..).le.trans
    (Nat.mul_le_mul_left _ (Nat.clog_mono_right 2 (Nat.add_le_add_right (Nat.sub_le ..) _)))

end Knowing.Capacity
