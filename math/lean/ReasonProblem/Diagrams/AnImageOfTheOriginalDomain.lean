import ReasonProblem.Diagrams.KeepingExactlyTheSameOutputs

/-! Transfer a whole image set through the domain restriction. Total
Replacement can now be applied just to that restricted domain. -/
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

variable {u : W}

def sameImage (d : Deduction h (domain p a b f)) (t : Deduction h (image p b u f)) :
    Deduction h (image p a u f) := by
  rw [imageForm] at t ⊢
  have v := atLatest t
  have k := d.more
  unfold older at k
  rw [domainRename p _ _ (push f)] at k
  apply Deduction.general
  apply Deduction.both
  · apply Deduction.assumeThat
    exact original (k.extra _) (.applyTo (v.left.extra _) (.right .given))
  exact .assumeThat (.applyTo (v.right.extra _) (input (k.extra _) (.right .given)))

def sameRange (d : Deduction h (domain p a b f)) (t : Deduction h (rangeOf p b f)) :
    Deduction h (rangeOf p a f) := by
  apply Deduction.useOne t
  have k := d.more
  unfold older at k ⊢
  rw [domainRename p _ _ (push f)] at k
  rw [rangeRename p _ (push f)]
  apply Deduction.exhibit none
  unfold supply
  rw [imageRename _ _ _ (back (up f) none)]
  exact sameImage (k.extra _) (.right .given)

def partialOn (d : Deduction h (cut p a f)) (u : Deduction h (single p a f))
    (t : Deduction h (totalRule p f)) : Deduction h (rangeOf p a f) := by
  apply Deduction.useOne d
  have k := u.more
  have l := t.more
  unfold older at k l ⊢
  rw [singleRename p _ (push f)] at k
  rw [totalRename (push f)] at l
  rw [rangeRename p _ (push f)]
  apply sameRange (.right .given)
  exact .applyTo ((totalAt none l).extra _) (totalOn (.right .given) (k.extra _))

end SetProof.PartialImages

end ReasonProblem.Diagrams.Reflection
