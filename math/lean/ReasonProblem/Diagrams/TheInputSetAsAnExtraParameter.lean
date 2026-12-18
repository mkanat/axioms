import ReasonProblem.Diagrams.TwoFormsOfReplacement

/-! Give the matrix a separate place for the original input set. This place
stays fixed when applying total Replacement over the filtered subset. -/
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

def withInput (p : Matrix (Option V)) : Formula V :=
  .all (.imp (single p none id) (rangeOf p none id))

def useInput (p : Matrix (Option V)) :
    Deduction (.and (.all (SetLanguage.replacement p)) (.all (SetLanguage.separation (.ex p))))
      (withInput p) := by
  rw [← filterIsSeparation]
  apply Deduction.general
  apply Deduction.assumeThat
  have l : Deduction (older (.and (.all (SetLanguage.replacement p)) (.all (filtered p))))
      (totalRule p id) := atLatest (.left .given)
  have r : Deduction (older (.and (.all (SetLanguage.replacement p)) (.all (filtered p))))
      (filterRule p id) := atLatest (.right .given)
  exact partialOn ((filterAt none r).extra _) (.right .given) (l.extra _)

def ignoringInput (p : Matrix V) : Matrix (Option V) :=
  rename p (liftVar (liftVar some))

theorem ignore (p : Matrix V) (x y : W) (l : Option V → W) :
    atTwo (ignoringInput p) x y l = atTwo p x y (fun i => l (some i)) := by
  apply sequential
  rintro (_|(_|i)) <;> rfl

theorem unneeded (p : Matrix V) : withInput (ignoringInput p) = partialImage p := by
  unfold withInput single atMostOne rangeOf image partialImage
  rw [ignore,ignore,ignore]
  rfl

def recover (p : Matrix V) :
    Deduction (withInput (ignoringInput p)) (SetLanguage.replacement p) := by
  rw [unneeded]
  exact fromPartial p

end SetProof.PartialImages

end ReasonProblem.Diagrams.Reflection
