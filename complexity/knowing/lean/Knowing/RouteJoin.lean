import Knowing.AddressBook

/-! # Reserving a route before its two endpoints meet -/

noncomputable section
namespace Knowing.CoreGap
open Finset
open scoped Classical

variable {L V I W : Type} [DecidableEq L] [DecidableEq V] [DecidableEq I] [Fintype I]
    {S : Finset L}

theorem many_columns {R : Finset (L × L)} (inside : R ⊆ S ×ˢ S)
    (many : S.card^2 < 2*R.card) :
    ∃ s ∈ S, ∃ T ⊆ S, S.card < 2*T.card ∧ ∀ k ∈ T, (s,k) ∈ R := by
  let T (s : L) := (R.filter (fun z => z.1 = s)).image Prod.snd
  have full (s : L) : (T s).card = (R.filter (fun z => z.1 = s)).card := by
    apply card_image_of_injOn
    intro x hx y hy eq
    exact Prod.ext ((mem_filter.mp hx).2.trans (mem_filter.mp hy).2.symm) eq
  have large : ∃ s ∈ S, S.card < 2*(T s).card := by
    by_contra! small
    have sum := sum_le_sum small
    simp only [full,← mul_sum,sum_const,smul_eq_mul] at sum
    have first : ∀ p ∈ R, p.1 ∈ S := fun _ h => (mem_product.mp (inside h)).1
    rw [← card_eq_sum_card_fiberwise (f := Prod.fst) first] at sum
    exact many.not_ge (by rwa [sq])
  obtain ⟨s,hs,h⟩ := large
  refine ⟨s,hs,T s,?_,h,?_⟩
  · intro k hk
    obtain ⟨z,hz,rfl⟩ := mem_image.mp hk
    exact (mem_product.mp (inside (mem_filter.mp hz).1)).2
  · intro k hk
    obtain ⟨z,hz,rfl⟩ := mem_image.mp hk
    rw [← (mem_filter.mp hz).2]
    exact (mem_filter.mp hz).1

/-- One first seed leaves a strict majority of second seeds
simultaneously available in all the roles of a request. -/
theorem choose_seed {tags : I → W → L → L → V} {x : W}
    {P : Finset (Position I L V)} (ok : P ⊆ catalog S tags x)
    (few : 2*(Fintype.card I*S.card^2 - P.card) < S.card^2) :
    ∃ s ∈ S, ∃ T ⊆ S, S.card < 2*T.card ∧
      ∀ k ∈ T, ∀ i, (i,s,k,tags i x s k) ∈ P := by
  let lost := catalog S tags x \ P
  let project (p : Position I L V) := (p.2.1,p.2.2.1)
  let B := lost.image project
  have cost : 2*B.card < S.card^2 := by
    apply (Nat.mul_le_mul_left 2 card_image_le).trans_lt
    unfold lost
    rwa [card_sdiff_of_subset ok,volume]
  let R := S ×ˢ S \ B
  have many : S.card^2 < 2*R.card := by
    have budget := card_le_card (show S ×ˢ S ⊆ R ∪ B by
      intro p hp
      by_cases h : p ∈ B
      · exact mem_union_right _ h
      · exact mem_union_left _ (mem_sdiff.mpr ⟨hp,h⟩))
    have bound := budget.trans (card_union_le _ _)
    rw [card_product,← sq] at bound
    omega
  obtain ⟨s,hs,T,sub,size,hit⟩ := many_columns sdiff_subset many
  refine ⟨s,hs,T,sub,size,?_⟩
  intro k hk i
  by_contra bad
  exact (mem_sdiff.mp (hit k hk)).2
    (mem_image.mpr ⟨_,mem_sdiff.mpr ⟨enters tags hs (sub hk) i,bad⟩,rfl⟩)

theorem meet {T U : Finset L} (t : T ⊆ S) (u : U ⊆ S)
    (ht : S.card < 2*T.card) (hu : S.card < 2*U.card) : ∃ k ∈ T, k ∈ U := by
  by_contra! bad
  have bound := card_le_card (union_subset t u)
  rw [card_union_of_disjoint (disjoint_left.mpr bad)] at bound
  omega

end Knowing.CoreGap
