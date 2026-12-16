import Knowing.Routing

/-! # Finding a large rectangle across a cut of the groups -/

noncomputable section
namespace Knowing.Deform
open Finset
open scoped Classical

variable {V G : Type} [Fintype V] [Fintype G] [DecidableEq G]

private theorem parts (u : V → G) (H : Finset G) :
    (inGroups u H).card + (inGroups u Hᶜ).card = Fintype.card V := by
  simp only [inGroups,mem_compl,card_filter_add_card_filter_not,card_univ]

theorem across (u v : V → G) (cap : ∀ g, 2*(fiber u g).card ≤ Fintype.card V) :
    ∃ H : Finset G, Fintype.card V ^ 2 ≤
      8*((inGroups u H).card * (inGroups v Hᶜ).card) := by
  let n := Fintype.card V
  by_cases z : n = 0
  · exact ⟨∅,by change n^2 ≤ _; simp [z]⟩
  let hs := univ.filter fun H => n ≤ 4*(inGroups u H).card
  have nonempty : hs.Nonempty := by
    refine ⟨univ,?_⟩
    have all : inGroups u (univ : Finset G) = univ := by ext; simp [inGroups]
    exact mem_filter.mpr ⟨mem_univ _,by rw [all,card_univ]; unfold n; omega⟩
  obtain ⟨H,hH,small⟩ := hs.exists_min_image Finset.card nonempty
  have a : n ≤ 4*(inGroups u H).card := (mem_filter.mp hH).2
  have b : n ≤ 4*(inGroups u Hᶜ).card := by
    have hn : H.Nonempty := by
      by_contra! e
      rw [e] at a
      simp [inGroups] at a
      contradiction
    obtain ⟨g,hg⟩ := hn
    have lt : 4*(inGroups u (H.erase g)).card < n := by
      by_contra! e
      exact (Nat.not_le_of_lt (card_erase_lt_of_mem hg))
        (small _ (mem_filter.mpr ⟨mem_univ _,e⟩))
    have sub : inGroups u H ⊆ inGroups u (H.erase g) ∪ fiber u g := by
      intro i hi
      by_cases p : u i = g
      · exact mem_union_right _ (mem_filter.mpr ⟨mem_univ _,p⟩)
      exact mem_union_left _ (mem_filter.mpr ⟨mem_univ _,mem_erase.mpr
        ⟨p,(mem_filter.mp hi).2⟩⟩)
    have e := (card_le_card sub).trans (card_union_le _ _)
    have c := cap g
    have d := parts u H
    unfold n at *
    omega
  have both := parts v H
  change (inGroups v H).card + (inGroups v Hᶜ).card = n at both
  by_cases p : n ≤ 2*(inGroups v Hᶜ).card
  · refine ⟨H,?_⟩
    rw [sq]
    exact (Nat.mul_le_mul a p).trans_eq (by ring)
  · refine ⟨Hᶜ,?_⟩
    rw [compl_compl,sq]
    exact (Nat.mul_le_mul b (show n ≤ 2*(inGroups v H).card by omega)).trans_eq (by ring)

end Knowing.Deform
