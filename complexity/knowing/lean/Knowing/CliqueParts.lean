import Knowing.GraphTape

/-! # Directed compatibility tests for disjoint parts of a simple graph -/

noncomputable section
namespace Knowing.CliqueBits
open Finset
open scoped Classical

open Blocks Fast Computability SimpleGraph

variable {X Y : Type} {L : X → X → Prop} {U : Y → Y → Prop} {K : X → Y → Prop}

def compatible (R : X → X → Prop) (s : Finset X) :=
  ∀ x ∈ s, ∀ y ∈ s, x ≠ y → R x y

def joined (L : X → X → Prop) (U : Y → Y → Prop) (K : X → Y → Prop) :
    X ⊕ Y → X ⊕ Y → Prop
  | .inl x, .inl y => L x y
  | .inr x, .inr y => U x y
  | .inl x, .inr y => K x y
  | .inr _, .inl _ => True

theorem joined_iff {s : Finset X} {t : Finset Y} :
    compatible (joined L U K) (s.disjSum t) ↔
      compatible L s ∧ compatible U t ∧ ∀ x ∈ s, ∀ y ∈ t, K x y := by
  constructor
  · intro ok
    exact ⟨fun x hx y hy ne => ok _ (inl_mem_disjSum.mpr hx) _
      (inl_mem_disjSum.mpr hy) (mt Sum.inl.inj ne),
      fun x hx y hy ne => ok _ (inr_mem_disjSum.mpr hx) _
        (inr_mem_disjSum.mpr hy) (mt Sum.inr.inj ne),
      fun x hx y hy => ok _ (inl_mem_disjSum.mpr hx) _ (inr_mem_disjSum.mpr hy) (by simp)⟩
  rintro ⟨l,u,k⟩ (x|x) hx (y|y) hy ne
  · exact l _ (inl_mem_disjSum.mp hx) _ (inl_mem_disjSum.mp hy) (ne ∘ congrArg _)
  · exact k _ (inl_mem_disjSum.mp hx) _ (inr_mem_disjSum.mp hy)
  · trivial
  exact u _ (inr_mem_disjSum.mp hx) _ (inr_mem_disjSum.mp hy) (ne ∘ congrArg _)

theorem compatible.image [DecidableEq Y] {s : Finset X} {f : X → Y}
    (h : ∀ x ∈ s, ∀ y ∈ s, x ≠ y → U (f x) (f y)) :
    compatible U (s.image f) := by
  intro a ha b hb ne
  obtain ⟨x,hx,rfl⟩ := mem_image.mp ha
  obtain ⟨y,hy,rfl⟩ := mem_image.mp hb
  exact h x hx y hy (ne ∘ congrArg f)

variable [Code X] [Fintype X]

def instanceOf (R : X → X → Prop) (k : ℕ) : CliqueInstance :=
  (graph (Fintype.card X) (fun i j => R (orderAll X i) (orderAll X j)),k)

theorem accepts_iff (R : X → X → Prop) (k : ℕ) :
    instanceOf R k ∈ cliqueLanguage ↔ ∃ s, compatible R s ∧ k ≤ s.card := by
  rw [mem_cliqueLanguage_iff_exists_isClique_le]
  change (∃ t : Finset (Fin (Fintype.card X)),
      (make (fun i j => R (orderAll X i) (orderAll X j))).IsClique (t : Set _) ∧ k ≤ t.card) ↔ _
  constructor
  · rintro ⟨t,h,card⟩
    exact ⟨t.image (orderAll X),compatible.image (fun _ ha _ hb ne => (h ha hb ne).2.1),
      by rwa [card_image_of_injective _ (orderAll X).injective]⟩
  rintro ⟨s,h,card⟩
  refine ⟨s.image (orderAll X).symm,?_,by rwa [card_image_of_injective _ (orderAll X).symm.injective]⟩
  intro a ha b hb ne
  obtain ⟨x,hx,rfl⟩ := mem_image.mp ha
  obtain ⟨y,hy,rfl⟩ := mem_image.mp hb
  have neq : x ≠ y := ne ∘ congrArg _
  refine ⟨ne,?_,?_⟩
  · simp only [Equiv.apply_symm_apply]; exact h _ hx _ hy neq
  simp only [Equiv.apply_symm_apply]
  exact h _ hy _ hx neq.symm

end Knowing.CliqueBits
