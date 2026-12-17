import ReasonProblem.Diagrams.QuestionsAboutProofExistence

/-! The truth of a sentence in the proposed model and existence of a
proof are queried at different addresses. One comparison system can give
both kinds of answer under exactly two conditions. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Interval.Possibility
open Sign Space Line Formation CollectionRatioSyntax

open Henkin SetProof SetProof.Completion

open Check
variable {s : Sign} {F : Axis s} {a : Row}

def combinedSystem (F : Axis s) := answers F (together fixedModel.bits)

theorem realizesBoth (F : Axis s) (g : ProofCases) (c : Consistent) :
    Realizes F (combinedSystem F) ∧ KnowsProofs F (combinedSystem F) := by
  have k := bothKinds g (bitsSplit g c)
  have t : Tells F (combinedSystem F) fixedModel := by
    intro V p f
    exact (reads F k _).trans ((atFormula _ (Coding.rename p f)).trans
      ((fixedModel.atCode _).trans (Coding.renamed _ _ p f id f (fun _ => rfl))))
  have m : fixedModel.Model := ⟨Completion.equality,Specific.fromConsistency g c⟩
  exact ⟨⟨allLaws F k,generates F k,(Tells.atAtoms t).model m,Tells.self t⟩,askProof F k⟩

theorem bothNecessary (m : Realizes F a) (t : KnowsProofs F a) : ProofCases ∧ Consistent :=
  ⟨KnowsProofs.cases t m.2.1,required m.2.2.1⟩

theorem exactBoth (F : Axis s) :
    (ProofCases ∧ Consistent) ↔ ∃ a, Realizes F a ∧ KnowsProofs F a :=
  ⟨fun ⟨g,c⟩ => ⟨_,realizesBoth F g c⟩,fun ⟨_,m,t⟩ => bothNecessary m t⟩

theorem proofImpliesTruth (m : Realizes F a) (t : KnowsProofs F a) (p : Statement)
    (k : Consult F a (proofAddress p)) : Consult F a (address p Empty.elim) :=
  (m.2.2.2 p Empty.elim).mpr
    (SetProof.Splits.consequence ((t p).mp k) _ m.2.2.1.1 m.2.2.1.2)

theorem noContradiction (m : Realizes F a) (t : KnowsProofs F a) :
    ¬Consult F a (proofAddress .bot) :=
  fun k => safe.mp (required m.2.2.1) ((t _).mp k)

end Interval.Possibility

end ReasonProblem.Diagrams.Reflection
