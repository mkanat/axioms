import Knowing.RecoverStars

/-! # Pair, triple and four-way intersection counts give the reconstruction hypotheses -/

noncomputable section
namespace Knowing.GuardProfile
open Finset
open scoped Classical

namespace View

variable {X I : Type} [Fintype I] {k d : ℕ} {a : View X I}

structure Bounds (a : View X I) (k d : ℕ) : Prop where
  high : d+1 < k
  two : ∀ P : Finset X, P.card = 2 → k ≤ (a.label P).card
  three : ∀ P : Finset X, P.card = 3 → d ≤ (a.label P).card ∧ (a.label P).card+1 < k
  four : ∀ P : Finset X, P.card = 4 → (a.label P).card < d

theorem label_union (a : View X I) (e f : Finset X) :
    a.label (e ∪ f) = a.label e ∩ a.label f := by
  ext
  simp [label,or_imp,forall_and]

theorem union_size {e f : Finset X} (he : e.card = 2) (hf : f.card = 2)
    (ne : e ≠ f) : ((e ∪ f).card = 3 ∧ meet e f) ∨ ((e ∪ f).card = 4 ∧ ¬meet e f) := by
  have lower : 3 ≤ (e ∪ f).card := by
    by_contra! no
    have le : (e ∪ f).card ≤ 2 := by omega
    exact ne ((eq_of_subset_of_card_le subset_union_left (le.trans he.ge)).trans
      (eq_of_subset_of_card_le subset_union_right (le.trans hf.ge)).symm)
  have eq := card_union_add_card_inter e f
  have iff' : 0 < (e ∩ f).card ↔ meet e f := by
    rw [card_pos]
    simp [Finset.Nonempty,meet]
  rw [← iff']
  omega

theorem Bounds.apart (h : a.Bounds k d) {e f : Finset X}
    (he : e.card = 2) (hf : f.card = 2) (ne : e ≠ f) :
    (a.label e ∩ a.label f).card+1 < k := by
  rw [← label_union]
  rcases union_size he hf ne with h₁|h₂
  · exact (h.three _ h₁.1).2
  have := h.four _ h₂.1
  have := h.high
  omega

theorem Bounds.neighbors (h : a.Bounds k d) {e f : Finset X}
    (he : e.card = 2) (hf : f.card = 2) :
    near d (a.label e) (a.label f) ↔ meet e f := by
  unfold near
  rw [← label_union]
  by_cases same : e = f
  · subst f
    rw [union_self]
    obtain ⟨x,hx⟩ := card_pos.mp (show 0 < e.card by omega)
    exact iff_of_true ((show d ≤ k by have := h.high; omega).trans (h.two _ he)) ⟨x,hx,hx⟩
  rcases union_size he hf same with h₁|h₂
  · exact iff_of_true (h.three _ h₁.1).1 h₁.2
  exact iff_of_false (not_le.mpr (h.four _ h₂.1)) h₂.2

theorem Bounds.clean (h : a.Bounds k d) (pairs : ∀ e ∈ a.edges, e.card = 2)
    (big : ∀ x, 4 ≤ (a.star x).card)
    (seen : ∀ x, ∀ i ∈ a.tag x, ∃ e ∈ a.edges, x ∈ e ∧ i ∈ a.label e) :
    a.Clean k d := by
  refine ⟨pairs,big,?_,⟨by have := h.high; omega,?_,?_⟩,
    fun e he f hf => h.neighbors (pairs _ he) (pairs _ hf),?_⟩
  · intro e he f hf eq
    by_contra ne
    have apart := h.apart (pairs _ he) (pairs _ hf) ne
    rw [eq,inter_self] at apart
    have := h.two _ (pairs _ hf)
    omega
  · intro U hu
    obtain ⟨e,he,rfl⟩ := mem_image.mp hu
    exact h.two _ (pairs _ he)
  · intro U hu V hv ne
    obtain ⟨e,he,rfl⟩ := mem_image.mp hu
    obtain ⟨f,hf,rfl⟩ := mem_image.mp hv
    exact h.apart (pairs _ he) (pairs _ hf) (ne ∘ congrArg _)
  intro x
  ext i
  rw [mem_biUnion]
  constructor
  · rintro ⟨U,hU,hi⟩
    obtain ⟨e,he,rfl⟩ := mem_image.mp hU
    exact (mem_filter.mp hi).2 x (mem_filter.mp he).2
  intro hi
  obtain ⟨e,he,hx,hit⟩ := seen _ _ hi
  exact ⟨_,mem_image.mpr ⟨e,mem_filter.mpr ⟨he,hx⟩,rfl⟩,hit⟩

end View

end Knowing.GuardProfile
