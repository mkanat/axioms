import ReasonProblem.Diagrams.ReadingEachSubset

/-! From any two linked answers to the two subsets one can decide the original
formula. The derivation uses only the given hypotheses, the natural deduction
rules and equality substitution. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace SetProof.Splits
open Check Completion Coding FiniteProof SetLanguage

variable {V : Type} {h p : Formula V} {a u v z w x y : V}

def forced (d : Deduction h (side p u a z)) (t : Deduction h (.member x u)) :
    Deduction h (.or (.equal x z) p) :=
  .right (.applyTo (sideAt x d).left t)

def disagree (n : Deduction h (deny (.equal z w))) (r : Deduction h (.equal x z))
    (s : Deduction h (.equal y w)) (g : Deduction h (.imp p (.equal x y))) :
    Deduction h (deny p) := by
  apply Deduction.assumeThat
  apply Deduction.applyTo (n.extra _)
  exact .trans (.symm (r.extra _))
    (.trans (.applyTo (g.extra _) (.right .given)) (s.extra _))

def compareValues (n : Deduction h (deny (.equal z w)))
    (l : Deduction h (.or (.equal x z) p)) (r : Deduction h (.or (.equal y w) p))
    (g : Deduction h (.imp p (.equal x y))) : Deduction h (splitOn p) := by
  apply Deduction.casesOf l
  · apply Deduction.casesOf (r.extra _)
    · exact .introR (disagree ((n.extra _).extra _) (.right (.left .given)) (.right .given)
        ((g.extra _).extra _))
    exact .introL (.right .given)
  exact .introL (.right .given)

def compareLinked (e : Deduction h (liftClosed SetLanguage.extensionality))
    (n : Deduction h (deny (.equal z w)))
    (d : Deduction h (side p u a z)) (k : Deduction h (side p v a w))
    (t : Deduction h (linkedAt u v x y)) : Deduction h (splitOn p) := by
  apply compareValues n (forced d t.left) (forced k t.right.left)
  apply Deduction.assumeThat
  apply Deduction.applyTo (t.right.right.extra _)
  exact sameSets (e.extra _) (d.extra _) (k.extra _) (.right .given)

def addSide (d : Deduction h (side p u a z)) (q : Formula (Option V)) :
    Deduction (.and (older h) q) (side (older p) (some u) (some a) (some z)) :=
  (sideMore d).extra _

def compareSets (e : Deduction h (liftClosed SetLanguage.extensionality))
    (n : Deduction h (deny (.equal z w)))
    (d : Deduction h (side p u a z)) (k : Deduction h (side p v a w))
    (t : Deduction h (linked u v)) : Deduction h (splitOn p) := by
  apply Deduction.useOne t
  apply Deduction.useOne (.right .given)
  exact compareLinked (closedMore (closedMore e _) _) (carry (carry n _) _)
    (addSide (addSide d _) _) (addSide (addSide k _) _) (.right .given)

end SetProof.Splits

end ReasonProblem.Diagrams.Reflection
