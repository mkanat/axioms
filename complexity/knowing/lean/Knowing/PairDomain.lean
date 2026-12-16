import Knowing.Horner
import Mathlib.Algebra.CharP.Basic

/-! # Halving an additive evaluation set in characteristic two -/

noncomputable section
namespace Knowing.Packing.Split
open Finset Inversions
open scoped Classical

variable {F : Type} [Field F] [CharP F 2] {S : Finset F} {a : F}

structure Plane (S : Finset F) : Prop where
  origin : 0 ∈ S
  plus : ∀ x ∈ S, ∀ y ∈ S, x+y ∈ S

omit [CharP F 2] in
theorem direction (h : 1 < S.card) : ∃ a ∈ S, a ≠ 0 := by
  by_contra! no
  have le := card_le_card (show S ⊆ {0} from fun i hi => mem_singleton.mpr (no i hi))
  simp at le
  omega

theorem two_zero : (2:F) = 0 := by
  simpa using CharP.cast_eq_zero F 2

theorem pair_add (a x y : F) : pair a (x+y) = pair a x + pair a y := by
  unfold pair
  calc
    _ = x*(x-a)+y*(y-a)+2*x*y := by ring
    _ = _ := by rw [two_zero]; ring

theorem next_plane (a : F) (p : Plane S) : Plane (S.image (pair a)) where
  origin := mem_image.mpr ⟨0,p.origin,by simp [pair]⟩
  plus := by
    intro x hx y hy
    obtain ⟨u,hu,rfl⟩ := mem_image.mp hx
    obtain ⟨v,hv,rfl⟩ := mem_image.mp hy
    exact mem_image.mpr ⟨u+v,p.plus u hu v hv,pair_add ..⟩

theorem pair_eq (a x y : F) : pair a x = pair a y ↔ x = y ∨ x = y+a := by
  rw [← sub_eq_zero,show pair a x - pair a y = (x-y)*(x-(y+a)) by
    unfold pair
    calc
      _ = (x-y)*(x-(y+a))+2*y*(x-y) := by ring
      _ = _ := by rw [two_zero]; ring,mul_eq_zero,sub_eq_zero,sub_eq_zero]

theorem half_plane (p : Plane S) (inS : a ∈ S) (nz : a ≠ 0) :
    S.card = (S.image (pair a)).card * 2 := by
  have same (y) (hy : y ∈ S.image (pair a)) :
      (S.filter (fun x => pair a x = y)).card = 2 := by
    obtain ⟨x,hx,rfl⟩ := mem_image.mp hy
    have eq : S.filter (fun z => pair a z = pair a x) = {x,x+a} := by
      ext z
      rw [mem_filter,pair_eq,mem_insert,mem_singleton]
      exact and_iff_right_of_imp (by rintro (rfl|rfl); exact hx; exact p.plus _ hx _ inS)
    rw [eq,card_pair]
    simp [nz]
  rw [card_eq_sum_card_fiberwise (f:=pair a) (s:=S) (t:=S.image (pair a))
    (fun x hx => mem_image_of_mem _ hx),sum_congr rfl same]
  simp

def halve (S : Finset F) (a : F) : S → S.image (pair a) :=
  fun x => ⟨pair a x.val,mem_image_of_mem _ x.property⟩

end Knowing.Packing.Split
