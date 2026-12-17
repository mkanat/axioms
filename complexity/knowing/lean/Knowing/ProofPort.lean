import Knowing.ProofBlock

/-! # A width-four proof of the forced padding literal, with all leaves checked -/

noncomputable section
namespace Knowing.ProofCut
open Finset
open scoped Classical

namespace Port

/-- Local variable names start at one. We use signed integers to print
the clauses from Zhang, Peitl and Szeider, Appendix A.1. -/
def signed (c : List ℤ) : Line ℕ :=
  (c.map fun x => (x.natAbs,decide (0 < x))).toFinset

def house : ℕ → Line ℕ
  | 0 => signed [-1, -4, -8]
  | 1 => signed [-2, -6, -8]
  | 2 => signed [-1, -6, 8]
  | 3 => signed [-4, -7, 8]
  | 4 => signed [-3, -5, 7]
  | 5 => signed [-2, 5, 6]
  | 6 => signed [-3, 4, -7]
  | 7 => signed [3, -5, 6]
  | 8 => signed [2, 5, 7]
  | 9 => signed [2, 3, 4]
  | _ => ∅

def rank (v : ℕ) := [3,5,8,4,6,2,7,1].idxOf v

def logbook : List ℕ := [8, 7, 4, 8, 9, 4, 2, 0, 5, 7, 4, 2, 1, 9, 6, 3, 0, 5, 7, 6, 3, 0, 2, 1]

private theorem line (i : ℕ) (c : List ℤ)
    (test : house i = signed c ∧ (signed c).card ≤ 4) :
    Tree rank house [i] (signed c) := use_row test.1 test.2

private theorem next {s t : List ℕ} {a b : List ℤ}
    (p : Tree rank house s (signed a)) (q : Tree rank house t (signed b))
    (x : ℕ) (u v c : List ℤ)
    (test : signed a = insert (x,true) (signed u) ∧ signed b = insert (x,false) (signed v) ∧
      signed u ∪ signed v = signed c ∧ Earlier rank (x,true) (signed u) ∧
      Earlier rank (x,true) (signed v) ∧ (signed c).card ≤ 4) :
    Tree rank house (s ++ t) (signed c) := by
  obtain ⟨ha,hb,he,h,k,r⟩ := test
  rw [ha] at p
  rw [hb] at q
  rw [← he] at r ⊢
  exact Tree.step (x,true) p q h k r

set_option maxHeartbeats 1000000 in
theorem force : Tree rank house logbook (signed [-1]) := by
  have t0 := line 0 [-1, -4, -8] (by decide)
  have t1 := line 1 [-2, -6, -8] (by decide)
  have t2 := line 2 [-1, -6, 8] (by decide)
  have t3 := line 3 [-4, -7, 8] (by decide)
  have t4 := line 4 [-3, -5, 7] (by decide)
  have t5 := line 5 [-2, 5, 6] (by decide)
  have t6 := line 6 [-3, 4, -7] (by decide)
  have t7 := line 7 [3, -5, 6] (by decide)
  have t8 := line 8 [2, 5, 7] (by decide)
  have t9 := line 9 [2, 3, 4] (by decide)
  have t10 := next t7 t4 3 [-5, 6] [-5, 7] [-5, 6, 7]
    (by unfold Earlier; decide)
  have t11 := next t7 t6 3 [-5, 6] [4, -7] [4, -5, 6, -7]
    (by unfold Earlier; decide)
  have t12 := next t9 t4 3 [2, 4] [-5, 7] [2, 4, -5, 7]
    (by unfold Earlier; decide)
  have t13 := next t9 t6 3 [2, 4] [4, -7] [2, 4, -7]
    (by unfold Earlier; decide)
  have t14 := next t5 t10 5 [-2, 6] [6, 7] [-2, 6, 7]
    (by unfold Earlier; decide)
  have t15 := next t5 t11 5 [-2, 6] [4, 6, -7] [-2, 4, 6, -7]
    (by unfold Earlier; decide)
  have t16 := next t8 t10 5 [2, 7] [6, 7] [2, 6, 7]
    (by unfold Earlier; decide)
  have t17 := next t8 t12 5 [2, 7] [2, 4, 7] [2, 4, 7]
    (by unfold Earlier; decide)
  have t18 := next t2 t0 8 [-1, -6] [-1, -4] [-1, -4, -6]
    (by unfold Earlier; decide)
  have t19 := next t2 t1 8 [-1, -6] [-2, -6] [-1, -2, -6]
    (by unfold Earlier; decide)
  have t20 := next t3 t0 8 [-4, -7] [-1, -4] [-1, -4, -7]
    (by unfold Earlier; decide)
  have t21 := next t13 t20 4 [2, -7] [-1, -7] [-1, 2, -7]
    (by unfold Earlier; decide)
  have t22 := next t15 t20 4 [-2, 6, -7] [-1, -7] [-1, -2, 6, -7]
    (by unfold Earlier; decide)
  have t23 := next t17 t18 4 [2, 7] [-1, -6] [-1, 2, -6, 7]
    (by unfold Earlier; decide)
  have t24 := next t14 t19 6 [-2, 7] [-1, -2] [-1, -2, 7]
    (by unfold Earlier; decide)
  have t25 := next t16 t23 6 [2, 7] [-1, 2, 7] [-1, 2, 7]
    (by unfold Earlier; decide)
  have t26 := next t22 t19 6 [-1, -2, -7] [-1, -2] [-1, -2, -7]
    (by unfold Earlier; decide)
  have t27 := next t21 t26 2 [-1, -7] [-1, -7] [-1, -7]
    (by unfold Earlier; decide)
  have t28 := next t25 t24 2 [-1, 7] [-1, 7] [-1, 7]
    (by unfold Earlier; decide)
  have t29 := next t28 t27 7 [-1] [-1] [-1]
    (by unfold Earlier; decide)
  exact t29

theorem covers : logbook.length = 24 ∧ logbook.toFinset = range 10 := by decide

theorem holds (v : ℕ → Bool) (h : ∀ i < 10, PrefixProof.TrueAt v (house i)) :
    v 1 = false := by
  have p := force.sound v fun i hi => h i (mem_range.mp (covers.2 ▸ List.mem_toFinset.mpr hi))
  simpa [PrefixProof.TrueAt,signed] using p

def model (v : ℕ) : Bool := decide (v ∈ [4,7,8])

theorem possible : model 1 = false ∧ ∀ i ∈ range 10, PrefixProof.TrueAt model (house i) := by
  unfold PrefixProof.TrueAt
  decide

end Port

end Knowing.ProofCut
