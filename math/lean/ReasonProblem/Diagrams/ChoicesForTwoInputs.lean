import ReasonProblem.Diagrams.EqualityOfInputs

/-! Read only two applications of the proposed graph. If their arguments agree,
the outputs agree. This is a deduction from an explicit graph property. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace SetProof.Splits
open Check Completion Coding FiniteProof SetLanguage

variable {V : Type} {h : Formula V} {x y u v w f : V}

def result (f u x : V) :=
  Formula.and (.member x u) (.and (applies f u x)
    (.all (.imp (applies (some f) (some u) none) (.equal none (some x)))))

def linkedAt (u v x y : V) :=
  Formula.and (.member x u) (.and (.member y v) (.imp (.equal u v) (.equal x y)))

def linked (u v : V) :=
  Formula.ex (.ex (linkedAt (some (some u)) (some (some v)) (some none) none))

def relate (a : Deduction h (result f u x)) (b : Deduction h (result f v y)) :
    Deduction h (linkedAt u v x y) := by
  apply Deduction.both a.left
  apply Deduction.both b.left
  apply Deduction.assumeThat
  apply Deduction.applyTo ((Deduction.specialize x b.right.right).extra _)
  exact changeInput (a.right.left.extra _) (.right .given)

def twoValues (a : Deduction h (uniqueChoice f u)) (b : Deduction h (uniqueChoice f v)) :
    Deduction h (linked u v) := by
  apply Deduction.useOne a
  apply Deduction.useOne (carry b _)
  apply Deduction.exhibit (some none)
  apply Deduction.exhibit none
  exact relate (f := some (some f)) (.right (.left .given)) (.right .given)

def graphAt (d : Deduction h (chooses w f)) (k : Deduction h (.member u w)) :
    Deduction h (uniqueChoice f u) :=
  .applyTo (.specialize u d.right) k

def pairLeft (d : Deduction h (paired w u v)) : Deduction h (.member u w) :=
  .applyTo (Deduction.specialize u d).right (.introL .same)

def pairRight (d : Deduction h (paired w u v)) : Deduction h (.member v w) :=
  .applyTo (Deduction.specialize v d).right (.introR .same)

def linkGraph (d : Deduction h (chooses w f)) (s : Deduction h (paired w u v)) :
    Deduction h (linked u v) :=
  twoValues (graphAt d (pairLeft s)) (graphAt d (pairRight s))

end SetProof.Splits

end ReasonProblem.Diagrams.Reflection
