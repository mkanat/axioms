import ReasonProblem.Diagrams.AnImageOfTheOriginalDomain

/-! Build deductions for both directions. Only the passage to partial inputs
needs Separation, applied to the formula saying that the input has some output.
-/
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

def fromTotalAt (t : Deduction h (totalRule p f)) (s : Deduction h (filterRule p f)) :
    Deduction h (partialRule p f) := by
  have l := t.more
  unfold older at l
  rw [totalRename (push f)] at l
  exact .general (.assumeThat (partialOn ((atLatest s).extra _) (.right .given) (l.extra _)))

def fromPartialAt (t : Deduction h (partialRule p f)) :
    Deduction h (totalRule p f) :=
  .general (.assumeThat (.applyTo ((atLatest t).extra _) (removeExistence (.right .given))))

def fromTotal (p : Matrix V) :
    Deduction (.and (SetLanguage.replacement p) (SetLanguage.separation (.ex p)))
      (partialImage p) := by
  rw [← filterIsSeparation]
  exact fromTotalAt (f := id) (p := p) (.left .given) (.right .given)

def fromPartial (p : Matrix V) :
    Deduction (partialImage p) (SetLanguage.replacement p) :=
  fromPartialAt (f := id) (p := p) .given

end SetProof.PartialImages

end ReasonProblem.Diagrams.Reflection
