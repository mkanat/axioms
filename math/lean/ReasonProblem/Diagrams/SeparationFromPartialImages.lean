import ReasonProblem.Diagrams.APartialIdentity

/-! Every instance of Separation, including tests mentioning the original set,
is a consequence of a single partial Replacement instance. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace SetProof.PartialImages
open Check Completion Coding FiniteProof SetLanguage

variable {V W X : Type} {p : Matrix V} {f : V → W} {g : W → X} {k : V → X}
  {x y a b : W} {h : Formula W}

variable (q : Formula (Option V))

def selectedRange (d : Deduction h (rangeOf (partialIdentity q) a f)) :
    Deduction h (selection q a f) := by
  apply Deduction.useOne d
  unfold older
  rw [selectionRename q _ (push f)]
  apply Deduction.exhibit none
  unfold supply
  rw [selectsRename _ _ _ (back (up f) none)]
  exact selectedImage q (.right .given)

def separationWithInput (r : Matrix V) :
    Deduction (withInput (partialIdentity r)) (testWithInput r) :=
  .general (selectedRange r (.applyTo (atLatest .given) (identitySingle r _ _)))

def separate :
    Deduction (withInput (partialIdentity (ignoringSet q))) (SetLanguage.separation q) := by
  rw [← unusedSet q]
  exact separationWithInput _

def restoreTest : Deduction (testWithInput (ignoringSet q)) (SetLanguage.separation q) := by
  rw [unusedSet q]
  exact .given

end SetProof.PartialImages

end ReasonProblem.Diagrams.Reflection
