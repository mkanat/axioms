import Knowing.Colour
import Knowing.Projection

/-!
# Mixing sufficient tests at a shared gate

A triple consists of arbitrary predicates on graphs. They may inspect
the same bits. We only require that joint success implies a matching.
At a permutation matrix an explanation assigns each edge to one piece.
The other pieces may also need it if the row is marked as repeated.
All pieces may use the same short list of absent edges.
-/

namespace Knowing.Split
open Finset Matching
variable {V : Type}

abbrev Triple (V : Type) := Fin 3 → Graph V → Prop

def Sound (f : Triple V) := ∀ g, (∀ t, f t g) → perfect g

structure Tests (V : Type) where
  owner : V → Fin 3
  repeated : Finset V
  zeros : Finset (V × V)

def Tests.asks (s : Tests V) (t : Fin 3) (i : V) := s.owner i = t ∨ i ∈ s.repeated

def Tests.forces (s : Tests V) (σ : Equiv.Perm V) (f : Triple V) :=
  ∀ t (g : Graph V), (∀ i, s.asks t i → g i (σ i)) →
    (∀ e ∈ s.zeros, ¬g e.1 e.2) → f t g

def survives (s : Tests V) (σ : Equiv.Perm V) (G : V × V → Bool) : Prop :=
  (∀ i, G (i,σ i) = true) ∧ (∀ e ∈ s.zeros, G e = false)

variable [Fintype V]

structure Explains (f : Triple V) (d w : ℕ) (σ : Equiv.Perm V) (s : Tests V) : Prop where
  balanced : Balanced s.owner
  copies : s.repeated.card ≤ d
  misses : s.zeros.card ≤ w
  legal : ∀ i, (i,σ i) ∉ s.zeros
  works : s.forces σ f

omit [Fintype V] in
theorem endpoints {f : Triple V} (hf : Sound f) {σ τ : Equiv.Perm V} {s u : Tests V}
    {G : V × V → Bool} (hs : s.forces σ f) (hu : u.forces τ f)
    (ss : survives s σ G) (i : V) (hi : i ∉ u.repeated)
    (other : ∀ j, j ≠ i → G (j,τ j) = true) (empty : ∀ e ∈ u.zeros, G e = false) :
    s.asks (u.owner i) i ∧ s.asks (u.owner i) (σ.symm (τ i)) := by
  let b := u.owner i
  let g : Graph V := fun x y =>
    (σ x = y ∧ s.asks b x) ∨ (τ x = y ∧ ∃ t, t ≠ b ∧ u.asks t x)
  have missing : ¬∃ t, t ≠ b ∧ u.asks t i := by
    rintro ⟨t,ht,h⟩
    exact ht (h.resolve_right hi).symm
  have inside (x y) (h : g x y) : G (x,y) = true := by
    rcases h with ⟨rfl,_⟩ | ⟨rfl,h⟩
    · exact ss.1 x
    · exact other x (fun he => missing (he ▸ h))
  have good (t) : f t g := by
    by_cases ht : t = b
    · subst t
      apply hs b g (fun x hx => Or.inl ⟨rfl,hx⟩)
      intro e he hg
      exact Bool.false_ne_true ((ss.2 e he).symm.trans (inside _ _ hg))
    · apply hu t g (fun x hx => Or.inr ⟨rfl,t,ht,hx⟩)
      intro e he hg
      exact Bool.false_ne_true ((empty e he).symm.trans (inside _ _ hg))
  obtain ⟨π,hπ⟩ := hf g good
  constructor
  · exact ((hπ i).resolve_right (fun h => missing h.2)).2
  · let j := π.symm (τ i)
    have hj : g j (τ i) := by simpa [j] using hπ (π.symm (τ i))
    rcases hj with ⟨he,h⟩ | ⟨he,h⟩
    · rw [← he, Equiv.symm_apply_apply]
      exact h
    · exact (missing (τ.injective he ▸ h)).elim

theorem mixing [DecidableEq V] {f : Triple V} (hf : Sound f) {d w : ℕ}
    {σ τ : Equiv.Perm V} {s u : Tests V} {G : V × V → Bool}
    (hs : Explains f d w σ s) (hu : Explains f d w τ u)
    (ss : survives s σ G) (su : survives u τ G) :
    distance s.owner (word σ s.owner τ) ≤ 3*d := by
  let j := σ.trans τ.symm
  have sub : univ.filter (fun i => s.owner i ≠ word σ s.owner τ i) ⊆
      (s.repeated ∪ u.repeated) ∪ s.repeated.image j := by
    intro i hi
    by_cases h : i ∈ s.repeated ∪ u.repeated
    · exact mem_union_left _ h
    have ns := fun m : i ∈ s.repeated => h (mem_union_left _ m)
    have nu := fun m : i ∈ u.repeated => h (mem_union_right _ m)
    obtain ⟨a,b⟩ := endpoints hf hs.works hu.works ss i nu (fun j _ => su.1 j) su.2
    have hi' : σ.symm (τ i) ∈ s.repeated := by
      by_contra n
      exact (mem_filter.mp hi).2 ((a.resolve_right ns).trans (b.resolve_right n).symm)
    exact mem_union_right _ (mem_image.mpr ⟨_,hi',by simp [j]⟩)
  refine le_trans (card_le_card sub) (le_trans (card_union_le _ _) ?_)
  have h₁ := card_union_le s.repeated u.repeated
  have h₂ : (s.repeated.image j).card ≤ s.repeated.card := card_image_le
  have h₃ := hs.copies
  have h₄ := hu.copies
  omega

end Knowing.Split
