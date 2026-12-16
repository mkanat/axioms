import Knowing.ReadCells

/-! # Small sets of endpoints remember the selected entries of a minterm -/

noncomputable section
namespace Knowing.Packing.Split
open Finset Inversions
open scoped Classical

open Matching
variable {X : Type} {k n : ℕ} {f : Finset X → Prop} {P : Finset X}

def minimal (f : Finset X → Prop) (P : Finset X) :=
  f P ∧ ∀ S ⊆ P, f S → S = P

structure CellMap (X : Type) (n : ℕ) where
  allowed : Graph (Fin n)
  loop : ∀ i, ¬allowed i i
  need : Fin n → Fin n → Finset X

namespace CellMap
variable (m : CellMap X n)

def make (x : Finset X) : Graph (Fin n) :=
  fun i j => m.allowed i j ∧ m.need i j ⊆ x

def realizes (k : ℕ) (f : Finset X → Prop) :=
  ∀ x, clique k (m.make x) ↔ f x

variable [Fintype X]

def reads (S : Finset (Fin n)) : Finset X :=
  univ.filter fun a => ∃ i ∈ S, ∃ j ∈ S, i ≠ j ∧ a ∈ m.need i j

theorem exact_read (h : m.realizes k f) (hp : minimal f P) :
    ∃ U, m.reads U = P := by
  obtain ⟨v,hv⟩ := (h _).mpr hp.1
  let U := univ.image v
  have sub : m.reads U ⊆ P := by
    intro a ha
    obtain ⟨i,hi,j,hj,ne,good⟩ := (mem_filter.mp ha).2
    obtain ⟨r,_,rfl⟩ := mem_image.mp hi
    obtain ⟨s,_,rfl⟩ := mem_image.mp hj
    exact (hv r s (fun e => ne (congrArg v e))).2 good
  have yes : clique k (m.make (m.reads U)) := by
    refine ⟨v,fun i j ne => ⟨(hv i j ne).1,fun a ha => mem_filter.mpr ⟨mem_univ _,v i,
      mem_image_of_mem v (mem_univ _),v j,mem_image_of_mem v (mem_univ _),?_,ha⟩⟩⟩
    intro e
    have z := (hv i j ne).1
    rw [e] at z
    exact m.loop _ z
  exact ⟨U,hp.2 _ sub ((h _).mp yes)⟩

theorem endpoints (h : m.realizes k f) (hp : minimal f P) (T : Finset X)
    (sub : T ⊆ P) :
    ∃ S, S.card ≤ 2*T.card ∧ T ⊆ m.reads S ∧ m.reads S ⊆ P := by
  obtain ⟨U,hu⟩ := m.exact_read h hp
  rw [← hu] at sub ⊢
  have pair (a : ↥T) : ∃ i ∈ U, ∃ j ∈ U, i ≠ j ∧ a.val ∈ m.need i j :=
    (mem_filter.mp (sub a.property)).2
  choose i hi j hj ok using pair
  let S := univ.image i ∪ univ.image j
  have small : S.card ≤ 2*T.card :=
    (card_union_le ..).trans ((Nat.add_le_add card_image_le card_image_le).trans
      (by simp [two_mul]))
  have below : S ⊆ U := by
    intro z hz
    rcases mem_union.mp hz with f|f
    · obtain ⟨a,_,rfl⟩ := mem_image.mp f
      exact hi a
    obtain ⟨a,_,rfl⟩ := mem_image.mp f
    exact hj a
  refine ⟨S,small,fun a ha => ?_,fun a ha => ?_⟩
  · let t : ↥T := ⟨a,ha⟩
    exact mem_filter.mpr ⟨mem_univ _,i t,mem_union_left _ (mem_image_of_mem _ (mem_univ _)),
      j t,mem_union_right _ (mem_image_of_mem _ (mem_univ _)),ok t⟩
  obtain ⟨x,hx,y,hy,u⟩ := (mem_filter.mp ha).2
  exact mem_filter.mpr ⟨mem_univ _,x,below hx,y,below hy,u⟩

end CellMap

end Knowing.Packing.Split
