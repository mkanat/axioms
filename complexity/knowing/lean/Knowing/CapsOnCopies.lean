import Knowing.CircuitBanks

/-! # Putting copies in a complete join and controlling the occupied indices -/

noncomputable section
namespace Knowing.RetainedClique
open Finset Knowing.CliqueBits Knowing.CircuitBanks
open scoped Classical

variable {J X : Type} {k : ℕ} {U : J → X → X → Prop}

def copies (U : J → X → X → Prop) (x y : J × X) :=
  x.1 = y.1 → U x.1 x.2 y.2

theorem on_copies (cap : ∀ j, Capped (U j) k) (D : Finset J)
    {S : Finset (J × X)} (cl : compatible (copies U) S)
    (use : ∀ z ∈ S, z.1 ∈ D) : S.card ≤ D.card*k := by
  rw [card_eq_sum_card_fiberwise (f:=Prod.fst) use]
  refine le_trans (sum_le_sum (g:=fun _ => k) ?_) (by simp)
  intro j _
  let R := S.filter (fun z => z.1 = j)
  have inj : Set.InjOn (fun z : J × X => z.2) ↑R := by
    intro x hx y hy eq
    exact Prod.ext ((mem_filter.mp hx).2.trans (mem_filter.mp hy).2.symm) eq
  change R.card ≤ k
  rw [← card_image_of_injOn inj]
  apply cap j
  apply compatible.image
  intro x hx y hy ne
  obtain ⟨h,e⟩ := mem_filter.mp hx
  obtain ⟨t,d⟩ := mem_filter.mp hy
  exact e ▸ cl _ h _ t ne (e.trans d.symm)

theorem fill_copies {D : Finset J} {W : J → Finset X}
    (good : ∀ j ∈ D, compatible (U j) (W j))
    (full : ∀ j ∈ D, (W j).card = k) :
    ∃ S, compatible (copies U) S ∧ S.card = D.card*k ∧
      ∀ z ∈ S, z.1 ∈ D ∧ z.2 ∈ W z.1 := by
  let V (j) := (W j).image (fun x => (j,x))
  have spec (z : J × X) : z ∈ D.biUnion V ↔ z.1 ∈ D ∧ z.2 ∈ W z.1 := by
    rcases z with ⟨j,t⟩
    simp [V]
  refine ⟨D.biUnion V,?_,?_,fun _ hz => (spec _).mp hz⟩
  · rintro ⟨i,z⟩ hz ⟨j,t⟩ ht ne (eq : i = j)
    subst j
    obtain ⟨hd,h⟩ := (spec _).mp hz
    exact good i hd _ h _ ((spec _).mp ht).2 (fun e => ne (Prod.ext rfl e))
  · have dis : Set.PairwiseDisjoint (↑D) V := by
      intro i _ j _ ne
      refine disjoint_left.mpr ?_
      rintro _ hx hy
      obtain ⟨_,_,rfl⟩ := mem_image.mp hx
      obtain ⟨_,_,eq⟩ := mem_image.mp hy
      exact ne (congrArg Prod.fst eq.symm)
    have card (i) (hi : i ∈ D) : (V i).card = k := by
      unfold V
      rw [card_image_of_injective _ (fun _ _ eq => congrArg Prod.snd eq)]
      exact full i hi
    rw [card_biUnion dis,sum_congr rfl card]
    simp

end Knowing.RetainedClique
