import Knowing.EdgeShadows

/-! # Four or more pairwise incident edges have a common center -/

noncomputable section
namespace Knowing.GuardProfile
open Finset
open scoped Classical

variable {X : Type} {E : Finset (Finset X)} {e f : Finset X} {x y : X}

def meet (e f : Finset X) := ∃ z, z ∈ e ∧ z ∈ f

theorem pair_of_two (size : e.card = 2) (hx : x ∈ e) (hy : y ∈ e) (ne : x ≠ y) :
    e = {x,y} :=
  (eq_of_subset_of_card_le (insert_subset hx (singleton_subset_iff.mpr hy) : ({x,y} : Finset X) ⊆ e)
    (by simp [size,ne])).symm

theorem other (size : e.card = 2) (hx : x ∈ e) :
    ∃ y, y ≠ x ∧ e = {x,y} := by
  obtain ⟨a,b,ne,rfl⟩ := card_eq_two.mp size
  simp only [mem_insert,mem_singleton] at hx
  rcases hx with rfl|rfl
  · exact ⟨_,ne.symm,rfl⟩
  exact ⟨_,ne,pair_comm _ _⟩

theorem triangle {z : X} (size : e.card = 2) (xy : x ≠ y) (xz : z ≠ x) (yz : z ≠ y)
    (one : meet e {x,y}) (two : meet e {x,z}) (three : meet e {y,z}) :
    e = {x,y} ∨ e = {x,z} ∨ e = {y,z} := by
  have choose {a b : X} (hit : meet e {a,b}) : a ∈ e ∨ b ∈ e := by
    obtain ⟨w,hw,how⟩ := hit
    simp only [mem_insert,mem_singleton] at how
    rcases how with rfl|rfl <;> simp [hw]
  rcases choose one with left|right
  · rcases choose three with hy|hz
    · exact Or.inl (pair_of_two size left hy xy)
    exact Or.inr (Or.inl (pair_of_two size left hz xz.symm))
  rcases choose two with hx|hz
  · exact Or.inl (pair_of_two size hx right xy)
  exact Or.inr (Or.inr (pair_of_two size right hz yz.symm))

theorem star_center (big : 4 ≤ E.card) (pairs : ∀ e ∈ E, e.card = 2)
    (all : ∀ e ∈ E, ∀ f ∈ E, meet e f) :
    ∃ x, ∀ e ∈ E, x ∈ e := by
  by_contra! no
  obtain ⟨e,he⟩ := card_pos.mp (show 0 < E.card by omega)
  obtain ⟨x,y,xy,rfl⟩ := card_eq_two.mp (pairs _ he)
  have find {a b : X} (hab : ({a,b} : Finset X) ∈ E) :
      ∃ z, {b,z} ∈ E ∧ z ≠ a ∧ z ≠ b := by
    obtain ⟨f,hf,miss⟩ := no a
    obtain ⟨v,hv,inF⟩ := all _ hab _ hf
    have bv : v = b := by
      simp only [mem_insert,mem_singleton] at hv
      exact hv.resolve_left (fun eq => miss (eq ▸ inF))
    obtain ⟨z,ne,eq⟩ := other (pairs _ hf) (bv ▸ inF : b ∈ f)
    subst f
    exact ⟨z,hf,fun h => miss (by simp [h]),ne⟩
  obtain ⟨z,yz,zx,zy⟩ := find he
  obtain ⟨w,xw,wy,wx⟩ := find (a:=y) (b:=x) (by rw [pair_comm]; exact he)
  obtain ⟨v,hy,hx⟩ := all _ yz _ xw
  have wz : w = z := by
    simp only [mem_insert,mem_singleton] at hy hx
    grind
  subst w
  have sub : E ⊆ {{x,y},{x,z},{y,z}} := by
    intro f hf
    simp only [mem_insert,mem_singleton]
    exact triangle (pairs _ hf) xy zx zy (all _ hf _ he) (all _ hf _ xw) (all _ hf _ yz)
  have bound := card_le_card sub
  have small : #({{x,y},{x,z},{y,z}} : Finset (Finset X)) ≤ 3 :=
    card_insert_le _ _ |>.trans (Nat.add_le_add_right (card_le_two) _)
  omega

end Knowing.GuardProfile
