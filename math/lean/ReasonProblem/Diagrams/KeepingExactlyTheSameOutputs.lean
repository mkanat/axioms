import ReasonProblem.Diagrams.UsingTheDefinedDomain

/-! The very pair that witnesses an output over the original input set proves
that its input was retained. Conversely every retained input is an original
input. -/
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

def defined (y : W) (t : Deduction h (atTwo p x y f)) :
    Deduction h (definedAt p x f) := by
  apply Deduction.exhibit y
  unfold supply
  rw [atTwoRename p _ _ (back f y)]
  exact t

def output (x : W) (l : Deduction h (.member x a)) (r : Deduction h (atTwo p x y f)) :
    Deduction h (contains p a y f) := by
  apply Deduction.exhibit x
  unfold supply
  rw [rename,atTwoRename p _ _ (back f x)]
  exact .both l r

def input (d : Deduction h (domain p a b f)) (t : Deduction h (contains p a y f)) :
    Deduction h (contains p b y f) := by
  apply Deduction.useOne t
  have k := d.more
  unfold older at k
  rw [domainRename p _ _ (push f)] at k
  unfold older
  rw [containsRename p _ _ (push f)]
  apply output none _ (.right (.right .given))
  exact .applyTo ((domainAt none k).right.extra _)
    (.both (.left (.right .given)) (defined _ (.right (.right .given))))

def original (d : Deduction h (domain p a b f)) (t : Deduction h (contains p b y f)) :
    Deduction h (contains p a y f) := by
  apply Deduction.useOne t
  have k := d.more
  unfold older at k
  rw [domainRename p _ _ (push f)] at k
  unfold older
  rw [containsRename p _ _ (push f)]
  apply output none _ (.right (.right .given))
  exact .left (.applyTo ((domainAt none k).left.extra _) (.left (.right .given)))

end SetProof.PartialImages

end ReasonProblem.Diagrams.Reflection
