import Knowing.ShortRefutation

/-! # Encoding the collisions of one family of exposed rows in disjoint blocks -/

noncomputable section
namespace Knowing.RowSearch
open Finset
open scoped Classical

variable {X I A : Type} {f : X × I → A} {B : Finset (X × I)} {E : Finset X}

/-- Every position in B is a copy of some row outside B in that same block. -/
def copied (E : Finset X) (B : Finset (X × I)) (f : X × I → A) :=
  ∀ p ∈ B, ∃ x ∈ E, (x,p.2) ∉ B ∧ f (x,p.2) = f p

variable [Fintype X] [Fintype I] [Fintype A] [Nonempty A]

theorem copy_cost (E : Finset X) (B : Finset (X × I)) :
    chance (copied E B : (X × I → A) → Prop) ≤ (E.card / (Fintype.card A:ℝ))^B.card := by
  let good := (univ : Finset (X × I → A)).filter (copied E B)
  let free := (univ : Finset (X × I)) \ B
  have witness (g : ↥good) (p : ↥B) :
      ∃ x : ↥E, (x.val,p.val.2) ∉ B ∧ g.val (x.val,p.val.2) = g.val p.val := by
    obtain ⟨x,hx,free,eq⟩ := (mem_filter.mp g.property).2 p.val p.property
    exact ⟨⟨x,hx⟩,free,eq⟩
  choose name outside read using witness
  let code := fun g : ↥good => (name g,fun u : ↥free => g.val u.val)
  have inj : Function.Injective code := by
    intro g h eq
    have same (p : X × I) (no : p ∉ B) : g.val p = h.val p :=
      congrFun (congrArg Prod.snd eq) ⟨p,mem_sdiff.mpr ⟨mem_univ _,no⟩⟩
    apply Subtype.ext
    funext p
    by_cases m : p ∈ B
    · let u : ↥B := ⟨p,m⟩
      have n : name g u = name h u := congrFun (congrArg Prod.fst eq) u
      exact (read g u).symm.trans ((same _ (outside g u)).trans (by rw [n]; exact read h u))
    exact same _ m
  have bound := Fintype.card_le_of_injective _ inj
  rw [Fintype.card_prod,Fintype.card_fun,Fintype.card_fun] at bound
  simp only [Fintype.card_coe] at bound
  have total : free.card + B.card = Fintype.card (X × I) := by
    rw [show free = univ \ B by rfl,card_sdiff_of_subset (subset_univ _),card_univ,
      Nat.sub_add_cancel (card_le_univ _)]
  have pos : 0 < (Fintype.card A:ℝ) := by exact_mod_cast Fintype.card_pos
  rw [chance,Advice.count_card,Fintype.card_fun,← total,Nat.cast_pow,pow_add,div_pow,
    div_le_div_iff₀ (by positivity) (by positivity)]
  rw [← mul_assoc]
  apply mul_le_mul_of_nonneg_right _ (by positivity)
  exact_mod_cast bound

omit [Fintype X] [Fintype A] [Nonempty A] in
def blocks (f : X × I → A) (x : X) := univ.image fun i : I => (i,f (x,i))

omit [Fintype X] [Fintype A] [Nonempty A] in
theorem size_blocks (f : X × I → A) (x : X) :
    (blocks f x).card = Fintype.card I := by
  unfold blocks
  rw [card_image_of_injective _ (fun _ _ e => congrArg Prod.fst e),card_univ]

omit [Fintype X] [Fintype A] [Nonempty A] in
theorem has_copies {l : ℕ} (bad :
    (E.biUnion (blocks f)).card + E.card*l ≤ E.card*Fintype.card I) :
    ∃ B ∈ (E ×ˢ (univ : Finset I)).powersetCard (E.card*l), copied E B f := by
  let U := E.biUnion (blocks f)
  have names (u : ↥U) : ∃ x ∈ E, f (x,u.val.1) = u.val.2 := by
    obtain ⟨x,m,h⟩ := mem_biUnion.mp u.property
    obtain ⟨i,_,eq⟩ := mem_image.mp h
    exact ⟨x,m,by rw [← eq]⟩
  choose src valid recover using names
  let R := (univ : Finset ↥U).image fun u => (src u,u.val.1)
  have len : R.card ≤ U.card := card_image_le.trans (by rw [card_univ,Fintype.card_coe])
  have many : E.card*l ≤ ((E ×ˢ (univ : Finset I)) \ R).card := by
    apply le_trans _ (le_card_sdiff ..)
    rw [card_product,card_univ]
    change U.card + _ ≤ _ at bad
    omega
  obtain ⟨B,sub,num⟩ := exists_subset_card_eq many
  have left := sub.trans sdiff_subset
  refine ⟨B,mem_powersetCard.mpr ⟨left,num⟩,?_⟩
  intro p m
  have inside : (p.2,f p) ∈ U := mem_biUnion.mpr
    ⟨p.1,(mem_product.mp (left m)).1,mem_image.mpr ⟨p.2,mem_univ _,rfl⟩⟩
  let u : ↥U := ⟨_,inside⟩
  refine ⟨src u,valid u,fun e => (mem_sdiff.mp (sub e)).2 ?_,recover u⟩
  exact mem_image.mpr ⟨u,mem_univ _,rfl⟩

end Knowing.RowSearch
