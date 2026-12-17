import ReasonProblem.Diagrams.OneComparisonAndConsistency

/-! For this sequence, totality and one
specified affirmative answer suffice for the full model condition.
The answer may also be expressed as reflexivity at one name. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Interval.Possibility.Approximate
open Sign Space Line Formation CollectionRatioSyntax
open Quantity CollectionOrderSyntax SetProof Completion Revision

variable {s : Sign} {F : Axis s} {n : Count} {b c d : Sign} {a : Record}

open Check

theorem conclusive (F : Axis s) :
    (Strict (forecast F) F.A F.C (mark F) ↔ Consistent) ∧
      (Strict (forecast F) F.A (mark F) F.C ↔ Confirms .bot) :=
  ⟨⟨fun h => (noProof F).mp h.1,fun g => ⟨(noProof F).mpr g,
    fun t => safe.mp g ((hasProof F).mp t)⟩⟩,
    ⟨fun h => (hasProof F).mp h.1,fun k => ⟨(hasProof F).mpr k,
      fun t => safe.mp ((noProof F).mp t) k⟩⟩⟩

theorem oneComparison (F : Axis s) :
    Realizes F (forecast F) ↔ Total s (forecast F) ∧ Weak (forecast F) F.A F.C (mark F) :=
  (forecastIff F).trans (and_congr (totalIff F).symm (noProof F).symm)

theorem atTheFirstName (F : Axis s) (t : Total s (forecast F)) :
    (decoded F (forecast F)).eq tip tip ↔ Consistent := by
  apply (keyAt F (fromTotal t) selfAddress).trans
  unfold answerKey selfAddress
  rw [formulaPlan]
  exact selfTest.symm

theorem oneEquality (F : Axis s) :
    Realizes F (forecast F) ↔ Total s (forecast F) ∧ (decoded F (forecast F)).eq tip tip := by
  refine (forecastIff F).trans ⟨?_,?_⟩
  · rintro ⟨g,c⟩
    have h := (totalIff F).mpr g
    exact ⟨h,(atTheFirstName F h).mpr c⟩
  rintro ⟨h,k⟩
  exact ⟨fromTotal h,(atTheFirstName F h).mp k⟩

theorem relativeIff (F : Axis s) :
    Weak (forecast F) F.A F.C (mark F) ↔
      Deduction.Equality Revision.limit ∧ Relative False Revision.limit :=
  (noProof F).trans exactRelative

end Interval.Possibility.Approximate

end ReasonProblem.Diagrams.Reflection
