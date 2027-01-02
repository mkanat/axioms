import Reverse.Compute
import Reverse.Interpolation
import Reverse.Trees

/-! Finite certificates for the small cases of the shortest reverse inference law. -/
namespace Reverse
open Finset Inference

namespace Small

/-- Decimal digits label two Entities, numbered from one. -/
private def vertex (i : ℕ) : V := {i / 10 - 1, i % 10 - 1}
private def block (L : List ℕ) := (L.map vertex).toFinset

/-- A certificate is a list of parent-child links, in order from the root.
For example, 1213 joins difference 12 to difference 13. -/
private def links (L : List ℕ) : Finset Q :=
  (L.map fun i => (vertex (min (i / 100) (i % 100)),vertex (max (i / 100) (i % 100)))).toFinset

private def visit (R : Finset V) : List ℕ → Finset V
  | [] => R
  | i::l => if vertex (i / 100) ∈ R then visit (insert (vertex (i % 100)) R) l else R

private theorem visit_reaches {L : List ℕ} {R S : Finset V} {x : V}
    (hc : Closed (fun _ => 0) (links L) S)
    (h : ∀ v ∈ R, v ∈ S ↔ x ∈ S) : ∀ v ∈ visit R L, v ∈ S ↔ x ∈ S := by
  induction L generalizing R with
  | nil => exact h
  | cons i L ih =>
    have hm : (vertex (min (i / 100) (i % 100)),vertex (max (i / 100) (i % 100))) ∈
        links (i::L) := by simp [links]
    have hk : Closed (fun _ => 0) (links L) S := by
      intro e he
      exact hc e (by simp [links] at he ⊢; exact Or.inr he)
    rw [visit]
    split
    · rename_i hr
      apply ih hk
      intro v hv
      rcases mem_insert.mp hv with rfl|hv
      · refine Iff.trans ?_ (h _ hr)
        rcases le_total (i / 100) (i % 100) with hi | hi
        · rw [min_eq_left hi,max_eq_right hi] at hm
          exact ⟨fun a => hc _ hm _ _ (.inr rfl) a le_rfl,
            fun a => hc _ hm _ _ (.inl rfl) a le_rfl⟩
        · rw [min_eq_right hi,max_eq_left hi] at hm
          exact ⟨fun a => hc _ hm _ _ (.inl rfl) a le_rfl,
            fun a => hc _ hm _ _ (.inr rfl) a le_rfl⟩
      · exact h _ hv
    · exact h

private theorem connected {D : Finset V} {L : List ℕ} {K : Finset Q}
    (x : ℕ) (sub : links L ⊆ K) (done : D ⊆ visit {vertex x} L) :
    Connected D K := by
  intro S hc a ha hsa b hb
  have h := visit_reaches (L := L) (R := {vertex x}) (S := S) (x := vertex x)
    (fun e he => hc e (sub he)) (by simp)
  exact (h _ (done hb)).mpr ((h _ (done ha)).mp hsa)

private theorem single (x : ℕ) : DoubleTree (block [x]) := by
  simpa [block] using DoubleTree.singleton (vertex x)

private theorem double {D : Finset V} (x : ℕ) (L L' : List ℕ)
    (cert : (∀ e ∈ D, e.card = 2) ∧ D.Nonempty ∧ links L ⊆ pairs D ∧
      (links L).card + 1 = D.card ∧
      links L' ⊆ pairs D \ links L ∧ D ⊆ visit {vertex x} L ∧ D ⊆ visit {vertex x} L') :
    DoubleTree D := by
  obtain ⟨two,ne,sub,count,sub',h,h'⟩ := cert
  rw [← questions_eq D two] at sub sub'
  exact ⟨ne,links L,sub,count,connected x (Subset.refl _) h,connected x sub' h'⟩

end Small

open Small

set_option maxHeartbeats 3000000
set_option maxRecDepth 10000

/-- Low block for the eight-Entity base of the general construction. -/
theorem baseU : DoubleTree ((diffs 8).filter (fun e => 0 ∈ e ∨ 1 ∈ e)) :=
  double 12 [1216, 1618, 1226, 2625, 2628, 2627, 2523, 2324, 1613, 1314, 1417, 1315]
    [1218, 1225, 2524, 2528, 2827, 2717, 2426, 1713, 1323, 1214, 1416, 1415]
    (by decide +kernel)

/-- High block for the eight-Entity base of the general construction. -/
theorem baseW : DoubleTree ((diffs 8).filter (fun e => 0 ∉ e ∧ 1 ∉ e ∧ e ≠ {2,3})) :=
  double 35 [3557, 5758, 3537, 3778, 3536, 3667, 6756, 5668, 6746, 4648, 4847, 5645, 6838]
    [3556, 5636, 3545, 4558, 5878, 5838, 7848, 4868, 6867, 6747, 4746, 6757, 5737]
    (by decide +kernel)

private def between (A B : Finset V) : Finset Q :=
  (pairs (A ∪ B)).filter fun e => e.1 ∈ A ∧ e.2 ∈ B ∨ e.1 ∈ B ∧ e.2 ∈ A

private theorem cross_eq {D A B : Finset V} (h : ∀ e ∈ D, e.card = 2) (s : A ∪ B ⊆ D) :
    cross A B = between A B := by
  rw [cross,between,questions_eq _ (fun e he => h e (s he))]

/-- Each of the following certificates gives a whole interval of target counts,
including when the given finite support sits in a larger universe. -/
private theorem interval {n k b l h : ℕ} (U M W : Finset V) (hb : b ≤ n)
    (lo : l ≤ k) (hi : k ≤ h)
    (u : DoubleTree U) (m : DoubleTree M) (w : DoubleTree W)
    (cert : U ∪ M ∪ W ⊆ diffs b ∧ Disjoint U M ∧ Disjoint U W ∧ Disjoint M W ∧
      2 ≤ (between U M).card ∧ 2 ≤ (between M W).card ∧
      (pairs (U ∪ M ∪ W)).card + 1 ≤ l + (U ∪ M ∪ W).card + (between U W).card ∧
      h + (U ∪ M ∪ W).card ≤ (pairs (U ∪ M ∪ W)).card + 1) :
    RankPossible n k := by
  obtain ⟨sub,um,uw,mw,e,f,a,c⟩ := cert
  have two (x) (hx : x ∈ U ∪ M ∪ W) : x.card = 2 :=
    (mem_powersetCard.mp (sub hx)).2
  rw [← questions_eq _ two] at a c
  rw [← cross_eq two subset_union_left] at e
  rw [← cross_eq two (union_subset (subset_union_right.trans subset_union_left)
    subset_union_right)] at f
  rw [← cross_eq two (union_subset (subset_union_left.trans subset_union_left)
    subset_union_right)] at a
  exact interpolate (sub.trans (diffs_mono hb)) rfl um uw mw u m w e f
    (a.trans (by omega)) (le_trans (by omega) c)

private theorem interval8 {n k : ℕ} (hb : 5 ≤ n) (lo : 8 ≤ k) (hi : k ≤ 9) :
    RankPossible n k := by
  refine interval (block [12]) (block [13, 14, 23, 34, 35])
    (block [15]) hb lo hi ?_ ?_ ?_ ?_
  · exact single 12
  · exact double 13 [1323, 2334, 3435, 3414]
      [1335, 3523, 1334, 1314]
      (by decide +kernel)
  · exact single 15
  · decide +kernel

private theorem interval10 {n k : ℕ} (hb : 5 ≤ n) (lo : 10 ≤ k) (hi : k ≤ 11) :
    RankPossible n k := by
  refine interval (block [12]) (block [13, 14, 23, 34, 35, 45])
    (block [25]) hb lo hi ?_ ?_ ?_ ?_
  · exact single 12
  · exact double 13 [1323, 2334, 3414, 1445, 4535]
      [1334, 3435, 3523, 3445, 1314]
      (by decide +kernel)
  · exact single 25
  · decide +kernel

private theorem interval11 {n k : ℕ} (hb : 5 ≤ n) (lo : 11 ≤ k) (hi : k ≤ 21) :
    RankPossible n k := by
  refine interval (block [15, 25, 35, 45]) (block [12])
    (block [13, 14, 23, 24, 34]) hb lo hi ?_ ?_ ?_ ?_
  · exact double 15 [1545, 4525, 2535]
      [1525, 1535, 3545]
      (by decide +kernel)
  · exact single 12
  · exact double 13 [1323, 2324, 2434, 3414]
      [1334, 1314, 1424, 3423]
      (by decide +kernel)
  · decide +kernel

private theorem interval22 {n k : ℕ} (hb : 6 ≤ n) (lo : 22 ≤ k) (hi : k ≤ 46) :
    RankPossible n k := by
  refine interval (block [13, 14, 15, 16, 34, 56]) (block [12])
    (block [23, 24, 25, 26, 35, 36, 45, 46]) hb lo hi ?_ ?_ ?_ ?_
  · exact double 13 [1334, 1316, 1615, 1514, 1556]
      [1314, 1416, 1656, 1315, 1434]
      (by decide +kernel)
  · exact single 12
  · exact double 23 [2335, 3525, 2336, 3626, 2524, 2446, 4645]
      [2326, 2646, 2325, 2545, 4524, 4636, 3635]
      (by decide +kernel)
  · decide +kernel

private theorem interval47 {n k : ℕ} (hb : 7 ≤ n) (lo : 47 ≤ k) (hi : k ≤ 85) :
    RankPossible n k := by
  refine interval (block [13, 14, 34, 35, 36, 47]) (block [12])
    (block [15, 16, 17, 23, 24, 25, 26, 27, 37, 45, 46, 56, 57, 67]) hb lo hi ?_ ?_ ?_ ?_
  · exact double 13 [1335, 3536, 3634, 1314, 3447]
      [1334, 1336, 3414, 1447, 3435]
      (by decide +kernel)
  · exact single 12
  · exact double 15 [1525, 1557, 5737, 3717, 3723, 1727, 2556, 5645, 5646, 4624, 4667, 5616, 2326]
      [1545, 4546, 4524, 2425, 2523, 2527, 2757, 5717, 2737, 1716, 5756, 2526, 5667]
      (by decide +kernel)
  · decide +kernel

/-- The capacities for five through seven Entities introduce counts 8 through 85. -/
theorem small {n k b : ℕ} (hb : b ≤ n) (hn : 5 ≤ b) (hu : b ≤ 7)
    (lo : capacity (b-1) < k) (hi : k ≤ capacity b) : RankPossible n k := by
  rcases show b = 5 ∨ b = 6 ∨ b = 7 by omega with rfl|rfl|rfl
  · change 7 < k at lo
    change k ≤ 21 at hi
    by_cases a : k ≤ 9
    · exact interval8 hb lo a
    by_cases c : k ≤ 11
    · exact interval10 hb (by omega) c
    exact interval11 hb (by omega) hi
  · change 21 < k at lo
    change k ≤ 46 at hi
    exact interval22 hb lo hi
  · change 46 < k at lo
    change k ≤ 85 at hi
    exact interval47 hb lo hi

end Reverse
