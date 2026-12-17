import ReasonProblem.Diagrams.NamingTheCommonReading

/-! Inside a deduction one can replace the first coordinate of an ordered pair
by an equal object. This establishes the substitution step for applications of
the graph in the Choice formula. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace SetProof.Splits
open Check Completion Coding FiniteProof SetLanguage

variable {V : Type} {h p q : Formula V} {x y u v z f : V}

def carry (d : Deduction h p) (q : Formula (Option V)) : Deduction (.and (older h) q) (older p) :=
  d.more.extra q

def changePair (d : Deduction h (paired z x y)) (l : Deduction h (.equal x u))
    (r : Deduction h (.equal y v)) : Deduction h (paired z u v) := by
  apply Deduction.general
  have a := Deduction.specialize none d.more
  apply Deduction.both
  · apply Deduction.assumeThat
    apply Deduction.casesOf (.applyTo (a.left.extra _) (.right .given))
    · exact .introL (.trans (.right .given) ((l.more.extra _).extra _))
    exact .introR (.trans (.right .given) ((r.more.extra _).extra _))
  apply Deduction.assumeThat
  apply Deduction.applyTo (a.right.extra _)
  apply Deduction.casesOf (.right .given)
  · exact .introL (.trans (.right .given) (.symm ((l.more.extra _).extra _)))
  exact .introR (.trans (.right .given) (.symm ((r.more.extra _).extra _)))

def changeOrdered (d : Deduction h (SetLanguage.ordered z x y)) (l : Deduction h (.equal x u)) :
    Deduction h (SetLanguage.ordered z u y) := by
  apply Deduction.useOne d
  apply Deduction.useOne (.right .given)
  apply Deduction.exhibit (some none)
  apply Deduction.exhibit none
  apply Deduction.both
  · exact changePair (.left (.right .given)) (carry (carry l _) _) (carry (carry l _) _)
  apply Deduction.both
  · exact changePair (.left (.right (.right .given))) (carry (carry l _) _) .same
  exact .right (.right (.right .given))

def changeInput (d : Deduction h (applies f x y)) (l : Deduction h (.equal x u)) :
    Deduction h (applies f u y) := by
  apply Deduction.useOne d
  apply Deduction.exhibit none
  apply Deduction.both (.left (.right .given))
  exact changeOrdered (.right (.right .given)) (carry l _)

end SetProof.Splits

end ReasonProblem.Diagrams.Reflection
