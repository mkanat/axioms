import ReasonProblem.Diagrams.TwoSubsets

/-! Specialization of the Separation instance gives an exact membership test on
either side. Under the condition the two subsets have the same members. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace SetProof.Splits
open Check Completion Coding FiniteProof SetLanguage

variable {V : Type} {h p : Formula V} {a u v z w x : V}

theorem atOld (p : Formula V) (x : V) : supply (older p) x = p :=
  (under p x id).trans (straight p id (fun _ => rfl))

def cutAt (a z : V) (d : Deduction h (demand p)) : Deduction h (cut p a z) := by
  have m := Deduction.specialize z d
  unfold demand supply at m
  rw [overRename] at m
  have e (x : V) : rename (older p) (place id x) = p := atOld p x
  rw [e] at m
  have n := Deduction.specialize a m
  unfold over supply at n
  rw [cutRename,e] at n
  exact n

def sideAt (x : V) (d : Deduction h (side p u a z)) :
    Deduction h (equiv (.member x u) (.and (.member x a) (.or (.equal x z) p))) := by
  have g := Deduction.specialize x d
  change Deduction h (equiv (.member x u)
    (.and (.member x a) (.or (.equal x z) (supply (older p) x)))) at g
  rw [atOld] at g
  exact g

def nonemptySide (d : Deduction h (side p u a z)) (t : Deduction h (.member z a)) :
    Deduction h (.member z u) :=
  .applyTo (sideAt z d).right (.both t (.introL .same))

def sameMembers (d : Deduction h (side p u a z)) (k : Deduction h (side p v a w))
    (t : Deduction h p) (x : V) : Deduction h (.imp (.member x u) (.member x v)) := by
  apply Deduction.assumeThat
  apply Deduction.applyTo ((sideAt x k).right.extra _)
  exact .both (.left (.applyTo ((sideAt x d).left.extra _) (.right .given))) (.introR (t.extra _))

def sideMore (d : Deduction h (side p u a z)) :
    Deduction (older h) (side (older p) (some u) (some a) (some z)) := by
  have k := d.more
  unfold older at k
  rw [sideRename] at k
  exact k

def sameSets (e : Deduction h (liftClosed SetLanguage.extensionality))
    (d : Deduction h (side p u a z)) (k : Deduction h (side p v a w))
    (t : Deduction h p) : Deduction h (.equal u v) := by
  apply Deduction.applyTo (applyExt u v e)
  apply Deduction.general
  exact .both (sameMembers (sideMore d) (sideMore k) t.more none)
    (sameMembers (sideMore k) (sideMore d) t.more none)

end SetProof.Splits

end ReasonProblem.Diagrams.Reflection
