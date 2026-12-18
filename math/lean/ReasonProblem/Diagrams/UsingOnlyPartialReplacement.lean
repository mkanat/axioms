import ReasonProblem.Diagrams.TranslatingAProofWriting

/-! A proof using only the partial scheme can be written in the format with a
separate Separation tag as well. The proof never needs to use that tag. -/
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

def asExplicit (s : Block V) (p : Matrix (Option V)) : Plan explicitInput s :=
  ⟨withInput p,.image (withInput p) (fork tip (Check.text (.more (.more (.more s))) p))
    (congrArg (Option.map withInput) (parsed _ _)),.given⟩

def allowTests : Rewrite justImages explicitInput where
  test := ⟨fun _ _ => none,fun _ _ => rfl⟩
  image := {
    read := fun s u => (parse (.more (.more (.more s))) u).map (asExplicit s)
    agrees := by
      intro V s u
      change ((parse (.more (.more (.more s))) u).map (asExplicit s)).map Plan.claim =
        (parse (.more (.more (.more s))) u).map withInput
      cases parse (.more (.more (.more s))) u <;> rfl }

def oneScheme : Source := source justImages
def bothExplicit : Source := source explicitInput

theorem toPartial (u w : Sign) : check oneScheme u (toOne.translate w) = check axioms u w :=
  toOne.preserves u w

theorem toTotal (u w : Sign) : check axioms u (fromOne.translate w) = check oneScheme u w :=
  fromOne.preserves u w

theorem makeExplicit (u w : Sign) :
    check bothExplicit u (allowTests.translate (toOne.translate w)) = check axioms u w :=
  (allowTests.preserves u _).trans (toPartial u w)

theorem makeImplicit (u w : Sign) :
    check axioms u (fromExplicit.translate w) = check bothExplicit u w :=
  fromExplicit.preserves u w

end SetProof.PartialImages

end ReasonProblem.Diagrams.Reflection
