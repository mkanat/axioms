import Knowing.GuardSubsets
import Knowing.OrderedProfile

/-! # The reported edge realizes exactly the subset test in the outside view -/

noncomputable section
namespace Knowing.GuardProfile
open Finset
open scoped Classical

open CliqueBits CircuitBanks

variable {X T I Z : Type} {k : ℕ} {a : Rooms X T} {E : X → X → Prop}
    {N : X → Finset (Position I)} {b : Bool} {L : Finset I}

def marked (b : Bool) (L : Finset I) :=
  L.image (fun i => (b,i))

theorem marked_card (b : Bool) (L : Finset I) : (marked b L).card = L.card :=
  card_image_of_injective _ (fun _ _ h => congrArg Prod.snd h)

theorem marked_side (b : Bool) (L : Finset I) : oneSide (marked b L) b := by
  intro j hj
  obtain ⟨i,_,rfl⟩ := mem_image.mp hj
  rfl

structure Outside (a : Rooms X T) (E : X → X → Prop) (N : X → Finset (Position I))
    (b : Bool) (v : View Z I) (f : Z → X) : Prop where
  inj : Function.Injective f
  off : ∀ z, a.role (f z) ≠ some b
  covers : ∀ x, a.role x ≠ some b → ∃ z, f z = x
  graph : ∀ z w, v.adjacent z w ↔ z ≠ w ∧ E (f z) (f w) ∧ E (f w) (f z)
  tags : ∀ z i, i ∈ v.tag z ↔ (b,i) ∈ N (f z)

variable [Fintype I] {v : View Z I} {f : Z → X}

theorem on_pair (pairs : ∀ e ∈ v.edges, e.card = 2) (size : L.card = k) :
    v.profile k L ↔ ∃ x y, v.adjacent x y ∧ L ⊆ v.tag x ∧ L ⊆ v.tag y := by
  constructor
  · rintro ⟨_,U,hU,sub⟩
    obtain ⟨e,he,rfl⟩ := mem_image.mp hU
    obtain ⟨x,y,ne,rfl⟩ := card_eq_two.mp (pairs _ he)
    exact ⟨x,y,⟨ne,he⟩,fun i hi => (mem_filter.mp (sub hi)).2 x (by simp),
      fun i hi => (mem_filter.mp (sub hi)).2 y (by simp)⟩
  rintro ⟨x,y,⟨_,he⟩,l,r⟩
  refine ⟨size,v.label {x,y},mem_image_of_mem _ he,fun i hi => mem_filter.mpr ⟨mem_univ _,?_⟩⟩
  intro z hz
  simp only [mem_insert,mem_singleton] at hz
  rcases hz with rfl|rfl
  · exact l hi
  exact r hi

theorem Outside.matches_profile (link : Outside a E N b v f)
    (pairs : ∀ e ∈ v.edges, e.card = 2) (pos : 0 < k) (size : L.card = k) :
    reports a E N (marked b L) ↔ v.profile k L := by
  have tags (z) : marked b L ⊆ N (f z) ↔ L ⊆ v.tag z := by
    constructor
    · exact fun sub _ hi => (link.tags _ _).mpr (sub (mem_image_of_mem _ hi))
    intro sub j hj
    obtain ⟨i,hi,rfl⟩ := mem_image.mp hj
    exact (link.tags _ _).mp (sub hi)
  rw [on_pair pairs size]
  constructor
  · rintro ⟨c,x,y,same,ne,e,e',sx,sy,l,r⟩
    obtain ⟨i,hi⟩ := card_pos.mp (show 0 < L.card by omega)
    have eq : b = c := same (b,i) (mem_image_of_mem _ hi)
    subst c
    obtain ⟨u,rfl⟩ := link.covers _ sx
    obtain ⟨w,rfl⟩ := link.covers _ sy
    exact ⟨u,w,(link.graph _ _).mpr ⟨ne ∘ congrArg f,e,e'⟩,(tags _).mp l,(tags _).mp r⟩
  rintro ⟨u,w,edge,l,r⟩
  obtain ⟨ne,e,e'⟩ := (link.graph _ _).mp edge
  exact ⟨b,f u,f w,marked_side _ _,link.inj.ne ne,e,e',link.off _,link.off _,
    (tags _).mpr l,(tags _).mpr r⟩


theorem three_guard_bound {h : ℕ} {V : Bool → View Z I} {g : Bool → Z → X}
    (link : ∀ b, Outside a E N b (V b) (g b))
    (low : ∀ b (S : Finset Z), S.card = 3 → ((V b).label S).card+h < k+2) :
    Triple a N k h := by
  intro b G same A size all
  obtain ⟨x,y,z,xy,xz,yz,rfl⟩ := card_eq_three.mp size
  obtain ⟨u,rfl⟩ := (link b).covers _ (all x (by simp)).1
  obtain ⟨v,rfl⟩ := (link b).covers _ (all y (by simp)).1
  obtain ⟨w,rfl⟩ := (link b).covers _ (all z (by simp)).1
  have uv : u ≠ v := xy ∘ congrArg (g b)
  have uw : u ≠ w := xz ∘ congrArg (g b)
  have vw : v ≠ w := yz ∘ congrArg (g b)
  let S : Finset Z := {u,v,w}
  have small := low b S (by simp [S,uv,uw,vw])
  have sub : G ⊆ marked b ((V b).label S) := by
    rintro ⟨a',i⟩ hi
    have eq : a' = b := same _ hi
    subst a'
    refine mem_image.mpr ⟨i,mem_filter.mpr ⟨mem_univ _,?_⟩,rfl⟩
    intro t ht
    apply ((link b).tags _ _).mpr
    apply (all _ ?_).2 hi
    simp only [S,mem_insert,mem_singleton] at ht
    rcases ht with rfl|rfl|rfl <;> simp
  have bound := card_le_card sub
  rw [marked_card] at bound
  omega

end Knowing.GuardProfile
