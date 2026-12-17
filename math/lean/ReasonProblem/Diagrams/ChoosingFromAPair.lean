import ReasonProblem.Diagrams.ChoicesForTwoInputs

/-! Obtain linked values from two inhabited objects using only Pairing and the
specified Choice sentence. In particular the argument does not select a
function in the metatheory. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace SetProof.Splits
open Check Completion Coding FiniteProof SetLanguage

variable {V : Type} {h : Formula V} {x y u v w : V}

def makePair (x y : V) (a : Deduction h (liftClosed SetLanguage.pairing)) :
    Deduction h (.ex (paired none (some x) (some y))) :=
  .specialize y (.specialize x a)

def familyOfTwo (s : Deduction h (paired w u v))
    (a : Deduction h (.member x u)) (b : Deduction h (.member y v)) :
    Deduction h (SetLanguage.family w) := by
  apply Deduction.general
  apply Deduction.assumeThat
  apply Deduction.casesOf
    (.applyTo ((Deduction.specialize none s.more).left.extra _) (.right .given))
  · apply Deduction.exhibit (some x)
    exact .changeRight (.symm (.right .given)) ((a.more.extra _).extra _)
  apply Deduction.exhibit (some y)
  exact .changeRight (.symm (.right .given)) ((b.more.extra _).extra _)

def closedMore {p : Statement} (d : Deduction h (liftClosed p))
    (q : Formula (Option V)) : Deduction (.and (older h) q) (liftClosed p) := by
  have e := carry d q
  unfold older at e
  rw [staysClosed] at e
  exact e

def useGraph (a : Deduction h (liftClosed SetLanguage.choice)) (s : Deduction h (paired w u v))
    (l : Deduction h (.member x u)) (r : Deduction h (.member y v)) :
    Deduction h (linked u v) := by
  apply Deduction.useOne (.applyTo (.specialize w a) (familyOfTwo s l r))
  exact linkGraph (.right .given) (carry s _)

def twoInputs (p : Deduction h (liftClosed SetLanguage.pairing))
    (a : Deduction h (liftClosed SetLanguage.choice))
    (l : Deduction h (.member x u)) (r : Deduction h (.member y v)) :
    Deduction h (linked u v) := by
  apply Deduction.useOne (makePair u v p)
  exact useGraph (closedMore a _) (.right .given) (carry l _) (carry r _)

def forTwo : Statement :=
  .all (.all (.all (.all
    (.imp (.member (some none) (some (some (some none))))
      (.imp (.member none (some (some none))) (linked (some (some (some none))) (some (some none))))))))

def smallChoice :
    Deduction (.and SetLanguage.pairing SetLanguage.choice) forTwo := by
  apply Deduction.general
  apply Deduction.general
  apply Deduction.general
  apply Deduction.general
  apply Deduction.assumeThat
  apply Deduction.assumeThat
  exact twoInputs (.left (.left (.left .given))) (.right (.left (.left .given)))
    (.right (.left .given)) (.right .given)

end SetProof.Splits

end ReasonProblem.Diagrams.Reflection
