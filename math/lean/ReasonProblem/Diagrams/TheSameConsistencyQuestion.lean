import ReasonProblem.Diagrams.UsingOnlyPartialReplacement

/-! The texts accepted with either replacement convention prove exactly the
same conclusions. The existing result on classical citations takes this back to
the original consistency question. -/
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

def Same (r t : Source) := ∀ u,
  (∃ w, check r u w = true) ↔ ∃ w, check t u w = true

theorem sameOne : Same axioms oneScheme := fun u =>
  ⟨fun ⟨w,k⟩ => ⟨_,(toPartial u w).trans k⟩,fun ⟨w,k⟩ => ⟨_,(toTotal u w).trans k⟩⟩

theorem sameExplicit : Same axioms bothExplicit := fun u =>
  ⟨fun ⟨w,k⟩ => ⟨_,(makeExplicit u w).trans k⟩,fun ⟨w,k⟩ => ⟨_,(makeImplicit u w).trans k⟩⟩

theorem oneReader (p : Statement) :
    (∃ w, check classical (closed p) w = true) ↔ ∃ w, check oneScheme (closed p) w = true :=
  (Splits.readers _).trans (sameOne _)

theorem twoReaders (p : Statement) :
    (∃ w, check classical (closed p) w = true) ↔ ∃ w, check bothExplicit (closed p) w = true :=
  (Splits.readers _).trans (sameExplicit _)

def Consistency (r : Source) := ∀ w, check r (closed .bot) w = false

theorem oneQuestion : Consistent ↔ Consistency oneScheme := by
  refine Splits.withoutClassical.trans ⟨?_,?_⟩
  · exact fun h w => (toTotal _ w).symm.trans (h _)
  exact fun h w => (toPartial _ w).symm.trans (h _)

theorem twoQuestions : Consistent ↔ Consistency bothExplicit := by
  refine Splits.withoutClassical.trans ⟨?_,?_⟩
  · exact fun h w => (makeImplicit _ w).symm.trans (h _)
  exact fun h w => (makeExplicit _ w).symm.trans (h _)

end SetProof.PartialImages

end ReasonProblem.Diagrams.Reflection
