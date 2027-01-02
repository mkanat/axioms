import Reverse.Support

/-!
# Why skipping a rank does not help

When both the targets and a shortest explanation determine three rank
classes, allowing extra comparisons between the bottom and top classes
cannot give another shortest explanation. Every difference must be related
to a middle one, and those chains cannot skip the middle.
-/

namespace Reverse
open Finset Inference

variable {D : Finset V} {T K L : Finset Q} {r s : V → ℝ}

/-- Removing comparisons across the entire interval [0,2] preserves
monotone chains contained in a strictly smaller subinterval. -/
private theorem no_skip {x y : V} {m : ℕ}
    (skip : ∀ e ∈ L, e ∉ K →
      (r e.1 = 0 ∧ r e.2 = 2) ∨ (r e.1 = 2 ∧ r e.2 = 0))
    (p : Chain r L x y m) (short : 0 < r x ∨ r y < 2) :
    Chain r (L ∩ K) x y m := by
  induction p with
  | start => exact .start
  | @step a b n e prev he j inc ih =>
    have kept : e ∈ K := by
      by_contra missing
      have lower := prev.correct.1
      have jump := skip _ he missing
      rcases j with rfl|rfl <;> simp only at jump <;> rcases jump with jump|jump <;>
        rcases short with h|h <;> linarith
    exact .step (ih (short.imp_right (lt_of_le_of_lt inc)))
      (mem_inter.mpr ⟨he,kept⟩) j inc

/-- Even after removing the optional comparisons, every difference remains
joined to the middle class. -/
private theorem keep_connected (desc : Describes r L (D ×ˢ D))
    (skip : ∀ e ∈ L, e ∉ K →
      (r e.1 = 0 ∧ r e.2 = 2) ∨ (r e.1 = 2 ∧ r e.2 = 0))
    {v : V} (hv : v ∈ D) (rank : r v = 1) :
    Connected D (L ∩ K) := by
  intro S closed x hx hs y hy
  have middle (z) (hz : z ∈ D) : z ∈ S ↔ v ∈ S := by
    have f := desc (z,v) (mem_product.mpr ⟨hz,hv⟩)
    rcases le_total (r z) (r v) with h|h
    · obtain ⟨_,_,p⟩ := (shortest_chain h L L.card).mp ⟨_,Subset.rfl,le_rfl,f⟩
      exact chain_cut closed (no_skip skip p (.inr (by rw [rank]; exact one_lt_two)))
    · obtain ⟨_,_,p⟩ := (shortest_chain h L L.card).mp ⟨_,Subset.rfl,le_rfl,f.symm⟩
      exact (chain_cut closed (no_skip skip p (.inl (by rw [rank]; exact zero_lt_one)))).symm
  exact (middle y hy).mpr ((middle x hx).mp hs)

/-- When all of D is determined by both T and K, a competing explanation
of at most the size of K uses only questions inside D. -/
private theorem competitor {n : ℕ} (desc : Describes r T (D ×ˢ D))
    (hL : RankReconstructs n r s T L) (ne : D.Nonempty) (size : L.card + 1 ≤ D.card) :
    L ⊆ questions D ∧ Describes r L (D ×ˢ D) := by
  have full : Connected D (D ×ˢ D) := by
    intro S closed x hx hs y hy
    exact closed (x,y) (mem_product.mpr ⟨hx,hy⟩) x y (.inl rfl) hs le_rfl
  have con := connected_of_describes (connected_of_describes full desc) hL.2.2
  have sub := restrict_support con ne (hL.1.trans sdiff_subset) size
  refine ⟨sub,?_⟩
  intro e he t ht
  apply desc _ he
  have st : Agrees s t L := by
    intro f hf
    have rs := desc f (mem_product.mpr (ends (sub hf))) s hL.2.1
    have rt := ht f hf
    exact ⟨rs.1.symm.trans rt.1,rs.2.symm.trans rt.2⟩
  intro f hf
  have rs := hL.2.1 f hf
  have st' := hL.2.2 f hf t st
  exact ⟨rs.1.trans st'.1,rs.2.trans st'.2⟩

theorem levels_possible {n k : ℕ} {U M : Finset V}
    (sub : D ⊆ diffs n) (t : T ⊆ questions D) (c : T.card = k)
    (p : K ⊆ questions D) (dis : Disjoint K T) (size : K.card + 1 = D.card)
    (kp : Describes (levels U M) K (D ×ˢ D)) (tp : Describes (levels U M) T (D ×ˢ D))
    (skip : ∀ e ∈ questions D \ (K ∪ T),
      (levels U M e.1 = 0 ∧ levels U M e.2 = 2) ∨
      (levels U M e.1 = 2 ∧ levels U M e.2 = 0))
    (middle : ∃ v ∈ D, levels U M v = 1) :
    RankPossible n k := by
  refine ⟨T,K,levels U M,t.trans (questions_mono sub),c,?_,?_⟩
  · refine ⟨fun e he => mem_sdiff.mpr ⟨questions_mono sub (p he),disjoint_left.mp dis he⟩,
      fun _ _ => ⟨Iff.rfl,Iff.rfl⟩,fun e he => kp e (mem_product.mpr (ends (t he)))⟩
  intro s L hL count
  obtain ⟨v,hv,rank⟩ := middle
  obtain ⟨localL,desc⟩ := competitor tp hL ⟨v,hv⟩ (by omega)
  have con : Connected D (L ∩ K) := by
    apply keep_connected desc _ hv rank
    intro e he missing
    exact skip _ (mem_sdiff.mpr ⟨localL he, fun h =>
      (mem_union.mp h).elim missing (mem_sdiff.mp (hL.1 he)).2⟩)
  have lower := connected_lower con
  have h₁ : L ∩ K = L := eq_of_subset_of_card_le inter_subset_left (by omega)
  have h₂ : L ∩ K = K := eq_of_subset_of_card_le inter_subset_right (by omega)
  exact ⟨h₁.symm.trans h₂,fun e he => tp e (mem_product.mpr (ends (p he))) s hL.2.1⟩

end Reverse
