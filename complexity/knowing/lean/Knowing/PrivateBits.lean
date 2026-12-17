import Knowing.ForbiddenColumn

/-! # Private variables in a minimal set of parity equations that forces a clause -/

noncomputable section
namespace Knowing.RowSearch
open Finset
open scoped Classical

variable {X V : Type}

def owners (S : X → Finset V) (E : Finset X) (v : V) := E.filter (fun x => v ∈ S x)

def boundary (S : X → Finset V) (E : Finset X) :=
  (E.biUnion S).filter (fun v => (owners S E v).card = 1)

theorem unique_owner {S : X → Finset V} {E : Finset X} {v : V}
    (h : v ∈ boundary S E) :
    ∃ x ∈ E, v ∈ S x ∧ ∀ y ∈ E, y ≠ x → v ∉ S y := by
  obtain ⟨x,hx⟩ := card_eq_one.mp (mem_filter.mp h).2
  have m := mem_filter.mp (show x ∈ owners S E v from hx.symm ▸ mem_singleton_self x)
  refine ⟨x,m.1,m.2,fun y hy diff mem => ?_⟩
  have p : y ∈ owners S E v := mem_filter.mpr ⟨hy,mem⟩
  rw [hx,mem_singleton] at p
  exact diff p

/-- The clause forbids one bit pattern on its support. -/
structure Clause (V : Type) where
  vars : Finset V
  pattern : V → Bool

def Clause.holds (C : Clause V) (z : V → Bool) := ∃ v ∈ C.vars, z v ≠ C.pattern v

def solves (S : X → Finset V) (b : X → Bool) (E : Finset X) (z : V → Bool) :=
  ∀ x ∈ E, (∑ v ∈ S x, z v) = b x

def forces (S : X → Finset V) (b : X → Bool) (W : Finset V) (a : V → Bool)
    (E : Finset X) (C : Clause V) :=
  ∀ z, (∀ v ∈ W, z v = a v) → solves S b E z → C.holds z

variable {S : X → Finset V} {b : X → Bool} {W : Finset V} {a : V → Bool}
    {F E : Finset X} {C : Clause V}

theorem repair {x : X} {v : V} (inS : v ∈ S x)
    (only : ∀ y ∈ E, y ≠ x → v ∉ S y) (free : v ∉ W) (away : v ∉ C.vars)
    (all : forces S b W a E C) : forces S b W a (E.erase x) C := by
  intro z fixed rest
  let bit := b x - (∑ i ∈ (S x).erase v, z i)
  let z' := Function.update z v bit
  have same (i : V) (h : i ≠ v) : z' i = z i := Function.update_of_ne h _ _
  have ext : ∀ i ∈ W, z' i = a i := fun i m =>
    (same i fun e => free (e ▸ m)).trans (fixed i m)
  have good : solves S b E z' := by
    intro y m
    by_cases e : y = x
    · subst y
      rw [← add_sum_erase _ z' inS,
        sum_congr rfl (g:=z) (fun i hi => same i (mem_erase.mp hi).1)]
      exact (show z' v = bit from Function.update_self ..) ▸ sub_add_cancel _ _
    · exact (sum_congr rfl (fun i hi => same i (fun p => only y m e (p ▸ hi)))).trans
        (rest y (mem_erase.mpr ⟨e,m⟩))
  obtain ⟨i,m,diff⟩ := all z' ext good
  exact ⟨i,m,fun e => diff ((same i fun p => away (p ▸ m)).trans e)⟩

theorem minimal (imp : forces S b W a E C) :
    ∃ F ⊆ E, forces S b W a F C ∧ boundary S F \ W ⊆ C.vars := by
  let family := E.powerset.filter fun U => forces S b W a U C
  have ok : E ∈ family := mem_filter.mpr ⟨mem_powerset.mpr (Subset.refl _),imp⟩
  obtain ⟨U,h,best⟩ := family.exists_min_image card ⟨E,ok⟩
  obtain ⟨sub,okU⟩ := mem_filter.mp h
  have inc := mem_powerset.mp sub
  refine ⟨U,inc,okU,?_⟩
  intro v hv
  obtain ⟨mem,free⟩ := mem_sdiff.mp hv
  obtain ⟨x,m,inS,only⟩ := unique_owner mem
  by_contra away
  have less : U.erase x ∈ family := mem_filter.mpr
    ⟨mem_powerset.mpr ((erase_subset ..).trans inc),repair inS only free away okU⟩
  exact (card_erase_lt_of_mem m).not_ge (best _ less)

end Knowing.RowSearch
