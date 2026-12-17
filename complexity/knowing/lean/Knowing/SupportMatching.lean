import Mathlib.Combinatorics.Hall.Finite
import Mathlib.Algebra.Order.BigOperators.Group.Finset
import Mathlib.Data.Finset.Max
import Mathlib.Data.Fintype.Prod
import Mathlib.Tactic.Linarith

/-! # Two fresh children for every new row -/

noncomputable section
namespace Knowing.PrefixProof
open Finset
open scoped Classical

variable {X : Type} [DecidableEq X]

def neighborhood (g : X → Finset X) (C : Finset X) := C ∪ C.biUnion g

def Fresh (g : X → Finset X) (C U : Finset X) :=
  ∃ next : (↥(U \ C) × Bool) → X, Function.Injective next ∧
    ∀ i, next i ∈ g i.1.val ∧ next i ∉ neighborhood g C

/-- A failed matching exhibits a group of new rows with too few available children. -/
theorem deficient {g : X → Finset X} {C U : Finset X} (h : ¬ Fresh g C U) :
    ∃ B ⊆ U \ C, ((B.biUnion g) \ neighborhood g C).card < 2 * B.card := by
  let V := U \ C
  let choices (i : ↥V × Bool) := g i.1.val \ neighborhood g C
  have fail : ¬ ∀ T : Finset (↥V × Bool), T.card ≤ (T.biUnion choices).card := by
    intro hall
    obtain ⟨f,inj,ok⟩ := (all_card_le_biUnion_card_iff_existsInjective' choices).mp hall
    exact h ⟨f,inj,fun i => mem_sdiff.mp (ok i)⟩
  obtain ⟨T,hT⟩ := not_forall.mp fail
  let B := T.image (fun i => i.1.val)
  refine ⟨B,?_,?_⟩
  · intro x hx
    obtain ⟨i,_,rfl⟩ := mem_image.mp hx
    exact i.1.property
  have size : T.card ≤ 2 * B.card := by
    let forget (i : ↥V × Bool) := (i.1.val,i.2)
    have inj : Function.Injective forget :=
      fun _ _ e => Prod.ext (Subtype.ext (congrArg Prod.fst e)) (congrArg (fun p : X × Bool => p.2) e)
    have sub : T.image forget ⊆ B ×ˢ (univ : Finset Bool) := by
      intro y hy
      obtain ⟨i,hi,rfl⟩ := mem_image.mp hy
      exact mem_product.mpr ⟨mem_image.mpr ⟨i,hi,rfl⟩,mem_univ _⟩
    have bound := card_le_card sub
    rwa [card_image_of_injective _ inj,card_product,card_univ,Fintype.card_bool,mul_comm] at bound
  have sub : (B.biUnion g) \ neighborhood g C ⊆ T.biUnion choices := by
    intro y hy
    obtain ⟨hit,free⟩ := mem_sdiff.mp hy
    obtain ⟨x,hx,e⟩ := mem_biUnion.mp hit
    obtain ⟨i,hi,rfl⟩ := mem_image.mp hx
    exact mem_biUnion.mpr ⟨i,hi,mem_sdiff.mpr ⟨e,free⟩⟩
  exact (card_le_card sub).trans_lt ((not_le.mp hT).trans_le size)

def price (g : X → Finset X) (C : Finset X) : ℤ :=
  (neighborhood g C).card - 3 * (C.card : ℤ)

/-- Absorbing a deficient set strictly reduces the price. -/
theorem absorb {g : X → Finset X} {C B U : Finset X} (sub : B ⊆ U \ C)
    (bad : ((B.biUnion g) \ neighborhood g C).card < 2 * B.card) :
    price g (C ∪ B) < price g C := by
  have dis : Disjoint C B :=
    disjoint_left.mpr (fun _ hc hb => (mem_sdiff.mp (sub hb)).2 hc)
  have cover : neighborhood g (C ∪ B) ⊆
      (neighborhood g C ∪ B) ∪ ((B.biUnion g) \ neighborhood g C) := by
    intro x hx
    by_cases old : x ∈ neighborhood g C
    · exact mem_union_left _ (mem_union_left _ old)
    rcases mem_union.mp hx with hx | hx
    · rcases mem_union.mp hx with e|e
      · exact (old (mem_union_left _ e)).elim
      · exact mem_union_left _ (mem_union_right _ e)
    obtain ⟨y,hy,e⟩ := mem_biUnion.mp hx
    rcases mem_union.mp hy with f|f
    · exact (old (mem_union_right _ (mem_biUnion.mpr ⟨y,f,e⟩))).elim
    · exact mem_union_right _ (mem_sdiff.mpr ⟨mem_biUnion.mpr ⟨y,f,e⟩,old⟩)
  have bound := (card_le_card cover).trans ((card_union_le _ _).trans
    (Nat.add_le_add_right (card_union_le _ _) _))
  unfold price
  rw [card_union_of_disjoint dis]
  omega

/-- Minimize only over the pool supplied by the two earlier lines. The proof of
`absorb` also lets us stop as soon as the matching succeeds. -/
theorem local_support {g : X → Finset X} {S U : Finset X} {D : ℕ}
    (sub : S ⊆ U) (degree : ∀ x ∈ S, (g x).card ≤ D)
    (expand : ∀ C ⊆ U, 4 * C.card ≤ (C.biUnion g).card) :
    ∃ C, S ⊆ C ∧ C ⊆ U ∧ C.card ≤ D * S.card ∧ Fresh g C U := by
  let options := U.powerset.filter fun C => S ⊆ C
  have first : S ∈ options := mem_filter.mpr ⟨mem_powerset.mpr sub,Subset.rfl⟩
  obtain ⟨C,hC,best⟩ := options.exists_min_image (price g) ⟨S,first⟩
  obtain ⟨hu,hs⟩ := mem_filter.mp hC
  have inside := mem_powerset.mp hu
  refine ⟨C,hs,inside,?_,?_⟩
  · have large := (expand C inside).trans
      (card_le_card (show C.biUnion g ⊆ neighborhood g C from subset_union_right))
    have upper := (card_union_le S (S.biUnion g)).trans
      (Nat.add_le_add_left (card_biUnion_le_card_mul S g D degree) _)
    have bound := best S first
    unfold price at bound
    change (neighborhood g S).card ≤ S.card + S.card * D at upper
    rw [mul_comm D]
    omega
  · by_contra bad
    obtain ⟨B,hB,small⟩ := deficient bad
    have extension : C ∪ B ∈ options := mem_filter.mpr
      ⟨mem_powerset.mpr (union_subset inside (hB.trans sdiff_subset)),
        hs.trans subset_union_left⟩
    exact (absorb hB small).not_ge (best _ extension)

end Knowing.PrefixProof
