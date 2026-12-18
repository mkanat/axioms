import ReasonProblem.Diagrams.LiftingACitationPlan

/-! Install the leaf conversions into the three formats. Each statement about a
parser covers both acceptance and rejection. -/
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

def toOne : Rewrite regular justImages where
  test := {
    read := fun s u => (parse (.more s) u).map (reduceTest s)
    agrees := by
      intro V s u
      change ((parse (.more s) u).map (reduceTest s)).map Plan.claim =
        (parse (.more s) u).map SetLanguage.separation
      cases parse (.more s) u <;> rfl }
  image := {
    read := fun s u => (parse (.more (.more s)) u).map (reduceImage s)
    agrees := by
      intro V s u
      change ((parse (.more (.more s)) u).map (reduceImage s)).map Plan.claim =
        (parse (.more (.more s)) u).map SetLanguage.replacement
      cases parse (.more (.more s)) u <;> rfl }

def fromExplicit : Rewrite explicitInput regular where
  test := {
    read := fun s u => (parse (.more (.more s)) u).map (expandTest s)
    agrees := by
      intro V s u
      change ((parse (.more (.more s)) u).map (expandTest s)).map Plan.claim =
        (parse (.more (.more s)) u).map testWithInput
      cases parse (.more (.more s)) u <;> rfl }
  image := {
    read := fun s u => (parse (.more (.more (.more s))) u).map (expandImage s)
    agrees := by
      intro V s u
      change ((parse (.more (.more (.more s))) u).map (expandImage s)).map Plan.claim =
        (parse (.more (.more (.more s))) u).map withInput
      cases parse (.more (.more (.more s))) u <;> rfl }

def fromOne : Rewrite justImages regular where
  test := ⟨fun _ _ => none,fun _ _ => rfl⟩
  image := fromExplicit.image

end SetProof.PartialImages

end ReasonProblem.Diagrams.Reflection
