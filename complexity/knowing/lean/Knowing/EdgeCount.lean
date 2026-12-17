import Knowing.PanelCost

/-! # One independently variable bit for every unordered cross-bin pair -/

noncomputable section
namespace Knowing.CliqueBits
open Finset
open scoped Classical

open Blocks Fast Computability Batch
open scoped Knowing.SATBits

variable {u : ℕ}

def number (x : Item u) := (orderAll (Masks u)).symm x.1

def entries (u : ℕ) : Finset (Pair u) := univ.filter fun p => number p.1 < number p.2
def ties (u : ℕ) : Finset (Pair u) := univ.filter fun p => p.1.1 = p.2.1

theorem member (p : Pair u) : p ∈ entries u ↔ number p.1 < number p.2 := by
  simp [entries]

theorem number_eq (x y : Item u) : number x = number y ↔ x.1 = y.1 :=
  (orderAll (Masks u)).symm.injective.eq_iff

theorem tie_count (u : ℕ) : (ties u).card = (2^u)^3 := by
  let A := Masks u
  let f : A × A × A → Pair u := fun a => ((a.1,a.2.1),(a.1,a.2.2))
  have eq : ties u = univ.image f := by
    ext ⟨⟨i,a⟩,⟨j,b⟩⟩
    simp [ties,f,A]
  have unique : Function.Injective f :=
    Function.LeftInverse.injective (g:=fun p => (p.1.1,p.1.2,p.2.2)) (fun _ => rfl)
  rw [eq,card_image_of_injective _ unique,card_univ]
  simp [A,Masks]
  ring

theorem entry_count (u : ℕ) :
    2*(entries u).card+(2^u)^3 = (2^u)^4 := by
  let F := entries u
  let G := F.image Prod.swap
  have rev (p : Pair u) : p ∈ G ↔ number p.2 < number p.1 := by
    constructor
    · intro h
      obtain ⟨x,hx,rfl⟩ := mem_image.mp h
      exact (member _).mp hx
    exact fun h => mem_image.mpr ⟨p.swap,(member _).mpr h,rfl⟩
  have split : (F ∪ G) ∪ ties u = univ := by
    ext p
    simp only [mem_union,F,member,rev,ties,mem_filter,mem_univ,true_and,
      ← number_eq,iff_true]
    rcases lt_trichotomy (number p.1) (number p.2) with h|h|h <;> tauto
  have a : Disjoint F G := disjoint_left.mpr fun x hx hy =>
    (not_lt_of_ge ((member _).mp hx).le) ((rev x).mp hy)
  have b : Disjoint (F ∪ G) (ties u) := by
    apply disjoint_left.mpr
    intro p hp ht
    have eq := (number_eq p.1 p.2).mpr (mem_filter.mp ht).2
    have := mem_union.mp hp
    rcases this with h|h
    · exact (ne_of_lt ((member _).mp h)) eq
    exact (ne_of_lt ((rev _).mp h)) eq.symm
  have hG : G.card = F.card := card_image_of_injective _ Prod.swap_injective
  have h := congrArg Finset.card split
  rw [card_union_of_disjoint b,card_union_of_disjoint a,hG,tie_count,card_univ] at h
  rw [two_mul]
  apply h.trans
  simp [Pair,Item,Cell,Masks]
  ring

def store (S : Finset (Pair u)) : Table (Masks u) :=
  fun p => decide (p ∈ S ∨ p.swap ∈ S)

theorem store_eq (S : Finset (Pair u)) (p : Pair u) :
    store S p = true ↔ p ∈ S ∨ p.swap ∈ S := by
  rw [store,decide_eq_true_eq]

theorem lookup {S : Finset (Pair u)} (sub : S ⊆ entries u)
    {p : Pair u} (hp : p ∈ entries u) : edge (store S) p.1 p.2 ↔ p ∈ S := by
  have lt := (member p).mp hp
  have ne : p.1.1 ≠ p.2.1 := mt (number_eq p.1 p.2).mpr (ne_of_lt lt)
  have back : p.swap ∉ S := fun h => (not_lt_of_ge lt.le) ((member p.swap).mp (sub h))
  constructor
  · intro h
    have one : p ∈ S ∨ p.swap ∈ S := (store_eq S p).mp h.1.2
    exact one.resolve_right back
  intro inside
  exact ⟨⟨ne,(store_eq S p).mpr (Or.inl inside)⟩,⟨Ne.symm ne,(store_eq S p.swap).mpr (Or.inr inside)⟩⟩

end Knowing.CliqueBits
