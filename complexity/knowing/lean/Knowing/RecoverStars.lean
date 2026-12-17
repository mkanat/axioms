import Knowing.TagView

/-! # A profile determines the graph and all its tags up to renaming -/

noncomputable section
namespace Knowing.GuardProfile
open Finset
open scoped Classical

namespace View
variable {X Y I : Type} [Fintype I] {k d : ℕ}
    {a : View X I} {b : View Y I}

/-- Any large family of pairwise incident labels fits in a single star. -/
theorem Clean.center (ok : Clean a k d) {C : Finset (Finset I)}
    (within : C ⊆ a.labels) (big : 4 ≤ C.card)
    (all : ∀ U ∈ C, ∀ V ∈ C, near d U V) :
    ∃ x, C ⊆ a.marks x := by
  let W := a.edges.filter fun e => a.label e ∈ C
  have got : C ⊆ W.image a.label := by
    intro U h
    obtain ⟨e,he,rfl⟩ := mem_image.mp (within h)
    exact mem_image.mpr ⟨e,mem_filter.mpr ⟨he,h⟩,rfl⟩
  have many : 4 ≤ W.card := big.trans ((card_le_card got).trans card_image_le)
  have pair : ∀ e ∈ W, e.card = 2 := fun _ h => ok.pairs _ (mem_filter.mp h).1
  have hit : ∀ e ∈ W, ∀ f ∈ W, meet e f := by
    intro e he f hf
    exact (ok.incidence _ (mem_filter.mp he).1 _ (mem_filter.mp hf).1).mp
      (all _ (mem_filter.mp he).2 _ (mem_filter.mp hf).2)
  obtain ⟨x,hx⟩ := star_center many pair hit
  refine ⟨x,?_⟩
  intro U h
  obtain ⟨e,he,rfl⟩ := mem_image.mp (got h)
  exact (ok.here (mem_filter.mp he).1).mpr (hx _ he)

theorem matching (l : Clean a k d) (r : Clean b k d)
    (same : a.labels = b.labels) (x : X) : ∃ y, a.marks x = b.marks y := by
  have sub (a : View X I) (z : X) : a.marks z ⊆ a.labels := image_mono _ (filter_subset _ _)
  have sub' (b : View Y I) (z : Y) : b.marks z ⊆ b.labels := image_mono _ (filter_subset _ _)
  obtain ⟨y,xy⟩ := r.center (same ▸ sub a x) (l.many x) l.cone
  obtain ⟨z,yz⟩ := l.center (same.symm ▸ sub' b y) (r.many y) r.cone
  have eq := l.exclusive (xy.trans yz)
  subst z
  exact ⟨y,Subset.antisymm xy yz⟩

theorem reconstruct (l : Clean a k d) (r : Clean b k d)
    (eq : ∀ L, a.profile k L ↔ b.profile k L) :
    ∃ σ : X ≃ Y, (∀ x, a.tag x = b.tag (σ x)) ∧
      ∀ x y, a.adjacent x y ↔ b.adjacent (σ x) (σ y) := by
  have same := restore l.gaps r.gaps eq
  choose f hf using matching l r same
  choose g hg using matching r l same.symm
  let σ : X ≃ Y := ⟨f,g,fun x => (l.exclusive ((hf x).trans (hg (f x))).subset).symm,
    fun y => (r.exclusive ((hg y).trans (hf (g y))).subset).symm⟩
  have at_x (x) : a.marks x = b.marks (σ x) := hf x
  refine ⟨σ,fun x => ?_,fun x y => ?_⟩
  · rw [← l.covered,← r.covered,at_x]
  rw [l.share,r.share,at_x,at_x,σ.injective.ne_iff]

end View

end Knowing.GuardProfile
