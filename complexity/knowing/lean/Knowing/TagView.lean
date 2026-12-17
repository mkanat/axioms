import Knowing.BigStars

/-! # The edge intersections and incident labels of a graph -/

noncomputable section
namespace Knowing.GuardProfile
open Finset
open scoped Classical

structure View (X I : Type) where
  edges : Finset (Finset X)
  tag : X → Finset I

namespace View
variable {X I : Type} [Fintype I] {k d : ℕ}

def label (a : View X I) (e : Finset X) :=
  univ.filter fun i => ∀ x ∈ e, i ∈ a.tag x

def labels (a : View X I) := a.edges.image a.label

def profile (a : View X I) (k : ℕ) := shadow k a.labels

def star (a : View X I) (x : X) := a.edges.filter fun e => x ∈ e

def marks (a : View X I) (x : X) := (a.star x).image a.label

def adjacent (a : View X I) (x y : X) := x ≠ y ∧ {x,y} ∈ a.edges

def near (d : ℕ) (U V : Finset I) := d ≤ (U ∩ V).card

structure Clean (a : View X I) (k d : ℕ) : Prop where
  pairs : ∀ e ∈ a.edges, e.card = 2
  big : ∀ x, 4 ≤ (a.star x).card
  unique : Set.InjOn a.label ↑a.edges
  gaps : Spaced k a.labels
  incidence : ∀ e ∈ a.edges, ∀ f ∈ a.edges, near d (a.label e) (a.label f) ↔ meet e f
  covered : ∀ x, (a.marks x).biUnion id = a.tag x

variable {a : View X I} {e : Finset X} {x y : X}

theorem Clean.many (ok : Clean a k d) (x : X) : 4 ≤ (a.marks x).card := by
  rw [marks,card_image_of_injOn (ok.unique.mono (show (a.star x : Set (Finset X)) ⊆ a.edges
    from fun _ h => (mem_filter.mp h).1))]
  exact ok.big x

theorem Clean.here (ok : Clean a k d) (he : e ∈ a.edges) :
    a.label e ∈ a.marks x ↔ x ∈ e := by
  constructor
  · intro h
    obtain ⟨f,hf,eq⟩ := mem_image.mp h
    obtain ⟨inE,hx⟩ := mem_filter.mp hf
    exact ok.unique inE he eq ▸ hx
  exact fun h => mem_image.mpr ⟨e,mem_filter.mpr ⟨he,h⟩,rfl⟩

theorem Clean.exclusive (ok : Clean a k d) (sub : a.marks x ⊆ a.marks y) : x = y := by
  by_contra ne
  have rare : a.star x ⊆ {{x,y}} := by
    intro f hf
    obtain ⟨e,h⟩ := mem_filter.mp hf
    have mem := (ok.here e).mp (sub ((ok.here e).mpr h))
    exact mem_singleton.mpr (pair_of_two (ok.pairs _ e) h mem ne)
  have := card_le_card rare
  rw [card_singleton] at this
  have := ok.big x
  omega

theorem Clean.share (ok : Clean a k d) :
    a.adjacent x y ↔ x ≠ y ∧ ∃ U ∈ a.marks x, U ∈ a.marks y := by
  constructor
  · rintro ⟨ne,h⟩
    exact ⟨ne,_,(ok.here h).mpr (by simp),(ok.here h).mpr (by simp)⟩
  rintro ⟨ne,U,h,h'⟩
  obtain ⟨f,hf,rfl⟩ := mem_image.mp h
  obtain ⟨ef,xm⟩ := mem_filter.mp hf
  exact ⟨ne,(pair_of_two (ok.pairs _ ef) xm ((ok.here ef).mp h') ne) ▸ ef⟩

theorem Clean.cone (ok : Clean a k d) :
    ∀ U ∈ a.marks x, ∀ V ∈ a.marks x, near d U V := by
  intro U hu V hv
  obtain ⟨e,he,rfl⟩ := mem_image.mp hu
  obtain ⟨f,hf,rfl⟩ := mem_image.mp hv
  exact (ok.incidence e (mem_filter.mp he).1 f (mem_filter.mp hf).1).mpr
    ⟨x,(mem_filter.mp he).2,(mem_filter.mp hf).2⟩

end View

end Knowing.GuardProfile
