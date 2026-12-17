import Knowing.ShiftCut

/-! # Joining the blocks while preserving the exact number of rows -/

noncomputable section
namespace Knowing.CircuitBanks
open Finset Knowing.CliqueBits
open scoped Classical

abbrev Stock (u b : ℕ) := Fin b × Arc u
variable {u b : ℕ}

def shifts (x y : Stock u b) := x.1 = y.1 → side x.2 y.2

theorem shifts_cap (u b : ℕ) : Capped (shifts (u:=u) (b:=b)) (b*u^2) := by
  intro W ok
  rw [card_eq_sum_card_fiberwise (t:=univ) (f:=Prod.fst) (fun _ _ => mem_univ _)]
  refine le_trans (sum_le_sum (g:=fun _ => u^2) ?_) (by simp)
  intro i _
  let L := W.filter (fun x => x.1 = i)
  have inj : Set.InjOn (fun z : Stock u b => z.2) (L : Set (Stock u b)) := by
    intro x hx y hy eq
    exact Prod.ext ((mem_filter.mp hx).2.trans (mem_filter.mp hy).2.symm) eq
  change L.card ≤ u^2
  rw [← card_image_of_injOn inj]
  apply side_cap
  apply compatible.image
  exact fun _ hx _ hy ne => ok _ (mem_filter.mp hx).1 _ (mem_filter.mp hy).1 ne
    ((mem_filter.mp hx).2.trans (mem_filter.mp hy).2.symm)

def lostArcs (seen : Stock u b → Prop) (i : Fin b) :=
  univ.filter (fun z : Arc u => ¬seen (i,z))

theorem shifts_full (seen : Stock u b → Prop)
    (few : ∀ i, (lostArcs seen i).card ≤ u) :
    ∃ W, compatible shifts W ∧ W.card = b*u^2 ∧ ∀ z ∈ W, seen z := by
  choose S cl size ok using fun i => survive _ (few i)
  let V := fun i => (S i).image (fun z => (i,z))
  have inV (z : Stock u b) : z ∈ univ.biUnion V ↔ z.2 ∈ S z.1 := by
    rcases z with ⟨i,t⟩
    simp [V]
  refine ⟨univ.biUnion V,?_,?_,?_⟩
  · rintro ⟨i,z⟩ hz ⟨j,t⟩ ht ne (eq : i = j)
    subst j
    exact cl i _ ((inV _).mp hz) _ ((inV _).mp ht)
      (fun e => ne (Prod.ext rfl e))
  · have dis : Set.PairwiseDisjoint (↑(univ : Finset (Fin b))) V := by
      intro i _ j _ ne
      refine disjoint_left.mpr ?_
      rintro _ hx hy
      obtain ⟨_,_,rfl⟩ := mem_image.mp hx
      obtain ⟨_,_,eq⟩ := mem_image.mp hy
      exact ne (congrArg Prod.fst eq.symm)
    have card (i : Fin b) : (V i).card = u^2 := by
      unfold V
      rw [card_image_of_injective _ (fun _ _ eq => congrArg Prod.snd eq)]
      exact size i
    rw [card_biUnion dis]
    simp [card]
  intro z hz
  by_contra no
  exact ok _ _ ((inV _).mp hz) (mem_filter.mpr ⟨mem_univ _,no⟩)

end Knowing.CircuitBanks
