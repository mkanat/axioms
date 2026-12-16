import Knowing.SearchCost

/-!
# Membership comparability is equivalent to P = NP

All clocks and all tape conversions in both directions are supplied.
P and NP below are the actual binary language classes imported from
Formal Conjectures. The comparator receives the row tapes used in
the observer reduction, with their usual convention on malformed inputs.
-/

noncomputable section
open Computability ComplexityTheory
namespace Knowing.Fast
open Blocks Hash Finset
open scoped Classical

variable {I : Type} {e : I → Word} {k : I → ℕ}

def assignment {k : ℕ} (x : Bits k) := List.ofFn (fun j => decide (j ∈ x))

theorem assigned {k : ℕ} (x : Bits k) (j : Fin k) :
    (assignment x).getD j.val false = decide (j ∈ x) := by
  simp [assignment,List.getD_eq_getElem?_getD]

theorem E.assignment {x : ∀ i, Bits (k i)} (hk : E e k) (hx : E e x) :
    E e (fun i => Fast.assignment (x i)) :=
  bits hk (((hx.ix k).mem (atIndex e k)).decide)

theorem assignment_iff (F : ThreeSATInstance) :
    (∃ x : Bits F.numVars, Extension.accepts F (assignment x) = true) ↔ F.IsSatisfiable := by
  simp only [Extension.accepts_iff,assigned,ThreeSATInstance.IsSatisfiable]
  constructor
  · rintro ⟨x,h⟩
    exact ⟨_,h⟩
  rintro ⟨v,h⟩
  refine ⟨univ.filter (fun j => v j),?_⟩
  have eq : (fun i => decide (i ∈ univ.filter (fun j => v j = true))) = v := by funext; simp
  rw [eq]
  exact h

theorem Reg.sat {F : I → ThreeSATInstance} (h : Reg e encodeThreeSAT F)
    (comp : ListsOutputs) : Test e (fun i => (F i).IsSatisfiable) := by
  let n := fun i => (F i).numVars
  let U := fun i => Bits (n i)
  have count : E e n := (h.map computableInPolyTime_numVars_threeSAT).number
  have w := (count.up U).assignment (inner e U)
  have formula : Reg (extra e U) encodeThreeSAT (fun x => F x.1) := by
    obtain ⟨g,hg,eq⟩ := h
    exact ⟨_,leftP.comp hg,fun x => by
      change g (left (paired (e x.1,put x.2))) = _
      rw [left_spec,eq]⟩
  have check : Point e (fun i (x : U i) => Extension.accepts (F i) (assignment x)) :=
    (formula.binary w.raw Extension.acceptsP).bit
  exact (check.exists_bits comp count).iff fun _ => assignment_iff _

end Knowing.Fast

namespace Knowing
open Fast Blocks

theorem equal_of_outputs (comp : ListsOutputs) : P = NP := by
  have sat := ((input raw).raw.map Book.codec.readP).sat comp
  have valid := ((input raw).raw.map Book.codec.validP).test
  have correct : Test raw (fun s => Book.counter s = true) := by
    exact (sat.and valid).iff fun _ => by simp only [Book.counter,Codec.counter,
      Bool.and_eq_true,decide_eq_true_eq]; rfl
  obtain ⟨f,time,eq⟩ := correct
  exact Book.search_iff.mpr ((p_iff _).mpr ⟨f,fun s => (eq s).symm,time⟩)

theorem equal_of_lists (comp : ListsProjections) : P = NP := equal_of_outputs comp.outputs

theorem equal_of_comparable (comp : ComparableSAT) : P = NP :=
  equal_of_lists comp.lists

theorem comparable_iff : ComparableSAT ↔ P = NP :=
  ⟨equal_of_comparable,Fast.comparable_of_equal⟩


theorem projections_iff : ListsProjections ↔ P = NP :=
  ⟨equal_of_lists,fun h => (comparable_iff.mpr h).lists⟩

theorem equal_of_answers (h : ListsAnswers Book.counter) : P = NP :=
  equal_of_lists h.projections


theorem outputs_iff : ListsOutputs ↔ P = NP :=
  ⟨equal_of_outputs,fun h => ListsProjections.outputs (projections_iff.mpr h)⟩

end Knowing
