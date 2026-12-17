import ReasonProblem.Diagrams.FromBitStabilityToLawfulAnswers

/-! The comparison limit answers proof questions
whenever it is total. With consistency it also gives the same equality,
membership and formula truth as the fixed interpretation. -/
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

theorem completeBy (F : Axis s) (g : ProofCases) : Complete F (forecast F) := by
  intro u
  obtain ⟨b,k⟩ := generates F (splitKey g) u
  exact ⟨b,((matchLimit F (keyConverges g)).reader _ _).mpr k⟩

theorem keyAt (F : Axis s) (g : ProofCases) (u : Sign) :
    Consult F (forecast F) u ↔ answerKey u :=
  ((matchLimit F (keyConverges g)).reader _ _).trans (reads F (splitKey g) u)

theorem proofAnswers (h : Total s (forecast F)) : KnowsProofs F (forecast F) := by
  intro p
  apply (keyAt F (fromTotal h) _).trans
  unfold answerKey
  rw [proofPlan]
  exact affirmative

theorem formulaAnswers (F : Axis s) (g : ProofCases) (c : Consistent) :
    Tells F (forecast F) fixedModel := by
  intro V p f
  apply (keyAt F g _).trans
  apply (atEveryBit g c _).trans
  apply (atFormula _ (Coding.rename p f)).trans
  exact (fixedModel.atCode _).trans (Coding.renamed _ _ p f id f (fun _ => rfl))

theorem forecastIff (F : Axis s) :
    Realizes F (forecast F) ↔ ProofCases ∧ Consistent := by
  constructor
  · intro h
    exact ⟨fromTotal h.1.2.1,required h.2.2.1⟩
  rintro ⟨g,c⟩
  have t : Tells F (forecast F) fixedModel := formulaAnswers F g c
  have m : fixedModel.Model := ⟨Completion.equality,Specific.fromConsistency g c⟩
  exact ⟨lawfulForecast F g,completeBy F g,(Tells.atAtoms t).model m,Tells.self t⟩

theorem sameDemand (F : Axis s) :
    Realizes F (forecast F) ↔ ∃ a, Realizes F a ∧ KnowsProofs F a :=
  (forecastIff F).trans (exactBoth F)

end Interval.Possibility.Approximate

end ReasonProblem.Diagrams.Reflection
