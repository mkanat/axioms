import Knowing.MarkedCores
import Knowing.SeparateLabels

/-! # Separating small unions and a counting obstruction to unrestricted unions -/

noncomputable section
namespace Knowing.ProofCut
open Finset
open scoped Classical

variable {X W Y Z V I T : Type} [DecidableEq X] [DecidableEq Y] [DecidableEq I]
    {trial : X → Z → Prop} {G : CoreGap.Board W Y}
    {w : ℕ} {desk : CoreGap.Desk G w} {D : CoreGap.Display desk V}
    {p : CoreGap.Stocks W Y} {F : I → Line V} {A : Finset X} {S : X → Finset I}

/-- If an inspected row checks y, and an input from the set for x
caused the check, both words have the address of the row. Separating
x from y only requires injectivity on {y} together with the batch. -/
theorem Report.separated (r : Report trial D F (A.biUnion S) p)
    (addr : I → X → T)
    (unique : ∀ i y, r.word i = some y → Set.InjOn (addr i) (insert y (A : Set X)))
    (tag : ∀ x ∈ A, ∀ i ∈ S x, ∀ y, r.word i = some y → addr i x = addr i y) :
    r.labels ⊆ A := by
  intro y hy
  obtain ⟨i,h,h'⟩ := mem_biUnion.mp hy
  obtain ⟨x,hx,hix⟩ := mem_biUnion.mp h
  have eq : r.word i = some y := by simpa using h'
  have same := unique i y eq (Set.mem_insert_of_mem _ (show x ∈ (A : Set X) from hx))
    (Set.mem_insert _ _) (tag x hx i hix y eq)
  exact same ▸ hx

/-- More words than slots implies that some word has no private slot.
One other word per shared slot suffices to cover its whole set. -/
theorem shared [Fintype X] [Fintype I] (S : X → Finset I)
    (more : Fintype.card I < Fintype.card X) :
    ∃ x, ∃ A : Finset X, x ∉ A ∧ A.card ≤ (S x).card ∧ S x ⊆ A.biUnion S := by
  have existsWord : ∃ x, ∀ i ∈ S x, ∃ y, y ≠ x ∧ i ∈ S y := by
    by_contra! all
    choose pick own only using all
    have inj : Function.Injective pick := by
      intro x y h
      exact Classical.byContradiction fun ne => only x y (Ne.symm ne) (h.symm ▸ own y)
    exact more.not_ge (Fintype.card_le_of_injective _ inj)
  obtain ⟨x,h⟩ := existsWord
  have sub (i : ↥(S x)) : ∃ y, y ≠ x ∧ i.val ∈ S y := h _ i.property
  choose y ne mem using sub
  refine ⟨x,univ.image y,?_,card_image_le.trans_eq (by simp),?_⟩
  · exact fun h => by
      obtain ⟨i,_,e⟩ := mem_image.mp h
      exact ne _ e
  intro i hi
  let a : ↥(S x) := ⟨i,hi⟩
  exact mem_biUnion.mpr ⟨_,mem_image_of_mem y (mem_univ a),mem _⟩

/-- The formula may vary with x. Only the sets of indices must stay fixed. -/
theorem accidental [Fintype X] [Fintype I] (S : X → Finset I) (input : X → I → Line V)
    (more : Fintype.card I < Fintype.card X) (bad : ∀ x, Contradiction (input x) (S x)) :
    ∃ x, ∃ A : Finset X, x ∉ A ∧ A.card ≤ (S x).card ∧ Contradiction (input x) (A.biUnion S) := by
  obtain ⟨x,A,miss,bound,sub⟩ := shared S more
  exact ⟨x,A,miss,bound,fun v ok => bad x v (fun i hi => ok i (sub hi))⟩

end Knowing.ProofCut
