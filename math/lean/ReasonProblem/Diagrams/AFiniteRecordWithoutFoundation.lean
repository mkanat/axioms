import ReasonProblem.Diagrams.KeepingTheAtomicAnswers

/-! No finite record from one of the constructed systems can
guarantee Foundation of the decoded membership, even among systems
satisfying every other target sentence. Protect any further finite range
of names at the same time. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Interval.Possibility.Modification
open Sign Space Line Formation CollectionRatioSyntax
open Quantity CollectionOrderSyntax Target Target.Rearrangement Henkin SetProof

variable {s : Sign} {F : Axis s} {A B : OnSigns} {n : Count} {a : Record}

variable {r : Row}

theorem change (g : Splits r) (m : (decoded F (answers F r)).Model)
    (e : recordedAt (answers F r) a) (n : Count) :
    ∃ q, Splits q ∧ Extends s (answers F q) a ∧ Complete F (answers F q) ∧
      Matches (decoded F (answers F r)) (decoded F (answers F q)) n ∧
      Fault (decoded F (answers F q)).view := by
  let d := plus (Calculated.bound a) n
  obtain ⟨B,t,k,v⟩ := matching m d
  have j := joinModel g k v
  have z := spliceCases g k d
  have u : Before r (splice d r B.bits) (Calculated.bound a) :=
    fun _ h => retained d r B.bits _ (h.then_le (le_sum _ _))
  exact ⟨_,z,⟨allLaws F z,(Calculated.sameRecord F g u).mp e⟩,generates F z,
    ⟨fun i b => (v.1 i b).trans (j.1 i b).symm,
      fun b h i => (v.2 b (h.then_le (le_sum_right _ _)) i).trans (j.2 i b).symm⟩,
      agreed j t⟩

theorem afterAnyRecord (m : A.Model) (e : recordedAt (answers F A.bits) a) (n : Count) :
    ∃ t, Extends s t a ∧ Complete F t ∧ Matches A (decoded F t) n ∧
      Fault (decoded F t).view := by
  have k := Tells.atAtoms (reports F m.cases)
  obtain ⟨_,_,d,c,⟨u,v⟩,p⟩ := change m.cases (k.model m) e n
  exact ⟨_,d,c,⟨fun i j => (k.1 i j).symm.trans (u i j),
    fun j h i => (k.2 i j).symm.trans (v j h i)⟩,p⟩

theorem conditional (g : Completion.ProofCases) (h : Check.Consistent)
    (e : recordedAt (proposed F) a) (n : Count) :
    ∃ t, Extends s t a ∧ Complete F t ∧ Matches fixedModel (decoded F t) n ∧
      Fault (decoded F t).view :=
  afterAnyRecord (A := fixedModel) ⟨Completion.equality,Completion.Specific.fromConsistency g h⟩ e n

end Interval.Possibility.Modification

end ReasonProblem.Diagrams.Reflection
