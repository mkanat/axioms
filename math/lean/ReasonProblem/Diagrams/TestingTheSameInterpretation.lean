import ReasonProblem.Diagrams.EightAxiomsAndOneScheme

/-! Neither change of schemes changes the proposed universe or either of its
two relations. The equivalence also works for the relative reading used in the
consistency test. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace SetProof.PartialImages
open Check Completion Coding FiniteProof SetLanguage

open Henkin Sign
variable {V : Type} {s : Block V}

variable {B : Candidate} {R : Prop}

def OrdinaryShort (B : Candidate) := ∀ p, Short p → B.Tests p
def RelativeShort (R : Prop) (B : Candidate) := ∀ p, Short p → Completion.Reads R B p

theorem sameInterpretation (e : Deduction.Equality B) : Ordinary B ↔ OrdinaryShort B :=
  ⟨fun h p k => conditional e h ((shortProof p).mpr (Splits.cited k)),
    fun h p k => conditional e h ((shortProof p).mp (Splits.cited k))⟩

theorem sameReading (e : Deduction.Equality B) : Relative R B ↔ RelativeShort R B :=
  ⟨fun h p k => Completion.preserves e h ((shortProof p).mpr (Splits.cited k)),
    fun h p k => Completion.preserves e h ((shortProof p).mp (Splits.cited k))⟩

theorem shortCondition : Consistent ↔ RelativeShort False singleModel :=
  oneReading.trans (sameReading Completion.equality)

theorem ordinaryCondition (g : ProofCases) : Consistent ↔ OrdinaryShort singleModel :=
  ⟨fun h => (sameInterpretation Completion.equality).mp (Specific.fromConsistency g h),
    fun h => Splits.allConsistent Completion.equality
      ((sameInterpretation Completion.equality).mpr h)⟩

end SetProof.PartialImages

end ReasonProblem.Diagrams.Reflection
