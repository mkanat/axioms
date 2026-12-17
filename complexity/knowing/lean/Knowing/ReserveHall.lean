import Knowing.ReserveClosure

/-! # Serving a fixed batch of requests after some positions are blocked -/

noncomputable section
namespace Knowing.CoreGap
open Finset
open scoped Classical

variable {X Y : Type} [DecidableEq X] [DecidableEq Y]
  {G : Board X Y} {A T U : Finset X} {Z : Finset Y}

/-- The invariant only talks about requests still to be served. -/
def Room (G : Board X Y) (A : Finset X) (Z : Finset Y) :=
  ∀ U : Finset X, Disjoint U A → U.card ≤ G.K →
    G.d * U.card ≤ (U.biUnion G.row \ Z).card

omit [DecidableEq X] in
theorem start (G : Board X Y) : Room G ∅ ∅ := by
  intro U _ h
  rw [sdiff_empty]
  have lower := Nat.mul_le_mul_right U.card G.margin
  rw [add_mul,mul_assoc] at lower
  have grow := G.expand U h
  omega

/-- A batch assigns disjoint bundles of positions to all its requests. -/
structure Batch (G : Board X Y) (T : Finset X) (Z : Finset Y) (p : X → Finset Y) : Prop where
  size : ∀ x ∈ T, (p x).card = G.d
  good : ∀ x ∈ T, p x ⊆ G.row x \ Z
  apart : ∀ x ∈ T, ∀ y ∈ T, x ≠ y → Disjoint (p x) (p y)

omit [DecidableEq X] in
theorem Room.serve (ok : Room G A Z) (out : Disjoint T A) (small : T.card ≤ G.K) :
    ∃ p, Batch G T Z p := by
  let edges (i : ↥T × Fin G.d) := G.row i.1.val \ Z
  have hall : ∀ V : Finset (↥T × Fin G.d), V.card ≤ (V.biUnion edges).card := by
    intro V
    let U := V.image (fun i => i.1.val)
    have sub : U ⊆ T := by
      intro x hx
      obtain ⟨i,_,rfl⟩ := mem_image.mp hx
      exact i.1.property
    have count : V.card ≤ G.d * U.card := by
      let strip (i : ↥T × Fin G.d) := (i.1.val,i.2)
      have inj : Function.Injective strip := fun _ _ h => Prod.ext
        (Subtype.ext (congrArg Prod.fst h)) (congrArg (fun i : X × Fin G.d => i.2) h)
      have bound := card_le_card (show V.image strip ⊆ U ×ˢ (univ : Finset (Fin G.d)) by
        intro i hi
        obtain ⟨v,hv,rfl⟩ := mem_image.mp hi
        exact mem_product.mpr ⟨mem_image.mpr ⟨v,hv,rfl⟩,mem_univ _⟩)
      rwa [card_image_of_injective _ inj,card_product,card_univ,Fintype.card_fin,mul_comm] at bound
    refine count.trans ((ok U (out.mono_left sub) ((card_le_card sub).trans small)).trans ?_)
    apply card_le_card
    intro y hy
    obtain ⟨hit,free⟩ := mem_sdiff.mp hy
    obtain ⟨x,hx,e⟩ := mem_biUnion.mp hit
    obtain ⟨v,hv,rfl⟩ := mem_image.mp hx
    exact mem_biUnion.mpr ⟨v,hv,mem_sdiff.mpr ⟨e,free⟩⟩
  obtain ⟨f,inj,edge⟩ := (all_card_le_biUnion_card_iff_existsInjective' edges).mp hall
  let p (x : X) := if h : x ∈ T then univ.image (fun i => f (⟨x,h⟩,i)) else ∅
  refine ⟨p,?_,?_,?_⟩
  · intro x hx
    have unique : Function.Injective (fun i => f (⟨x,hx⟩,i)) :=
      fun _ _ h => congrArg Prod.snd (inj h)
    simp [p,hx,card_image_of_injective _ unique]
  · intro x hx y hy
    simp only [p,dite_eq_left hx,mem_image] at hy
    obtain ⟨i,_,rfl⟩ := hy
    exact edge _
  · intro x hx y hy ne
    apply disjoint_left.mpr
    intro z h₁ h₂
    simp only [p,dite_eq_left hx,dite_eq_left hy,mem_image] at h₁ h₂
    obtain ⟨i,_,rfl⟩ := h₁
    obtain ⟨j,_,eq⟩ := h₂
    exact ne (congrArg (fun v : ↥T × Fin G.d => v.1.val) (inj eq.symm))

omit [DecidableEq X] in
theorem Batch.bound {p : X → Finset Y} (b : Batch G T Z p) (sub : U ⊆ T) :
    G.d * U.card ≤ (U.biUnion G.row \ Z).card := by
  have size : (U.biUnion p).card = G.d * U.card := by
    rw [card_biUnion (fun x hx y hy ne => b.apart x (sub hx) y (sub hy) ne)]
    rw [sum_congr rfl (fun x hx => b.size x (sub hx))]
    simp [mul_comm]
  rw [← size]
  apply card_le_card
  intro y hy
  obtain ⟨x,hx,h⟩ := mem_biUnion.mp hy
  obtain ⟨e,free⟩ := mem_sdiff.mp (b.good x (sub hx) h)
  exact mem_sdiff.mpr ⟨mem_biUnion.mpr ⟨x,hx,e⟩,free⟩

end Knowing.CoreGap
