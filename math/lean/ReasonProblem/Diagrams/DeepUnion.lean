import ReasonProblem.Diagrams.UnionReading

/-! An internal proof of Union. At the limit, if x is a member of omega then
its successor is an intermediate member witnessing that x belongs to the union.
-/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace FiniteProof
open Sign

variable {V : Type} {h : Claim V} {x t a : Expr V}

def unionEmpty : Strong h (hasUnion empty) := by
  apply showsUnion zero_in
  apply Proof.generalize
  apply Proof.assumeThat
  apply Proof.both
  · exact .assumeThat (.contradiction (empty_set (.right .given)))
  apply Proof.assumeThat
  apply Proof.useWitness (.right .given)
  exact .contradiction (empty_set (.left (.right (.right .given))))

def stepThrough (n : Strong h (number x)) (k : Strong h (throughMember t (successor x))) :
    Strong h (member t x) := by
  apply Proof.useWitness k
  let w := Claim.both (domain head)
    (.both (member head (up (successor x))) (member (up t) head))
  have m := n.old w
  have p := Proof.hypothesis (b := order) (m := true) (raise h) w
  have g := (succession (x := up x) m head).left.applyTo p.right.left
  apply Proof.split g
  · exact transit (m.extra _) (p.right.right.extra _) (.right .given)
  exact Proof.asMember (p.right.right.extra _) .same (.right .given)

def unionNext (n : Strong h (number x)) : Strong h (hasUnion (successor x)) := by
  apply showsUnion (.first n)
  apply Proof.generalize
  apply Proof.assumeThat
  apply Proof.both
  · apply Proof.assumeThat
    exact showsThrough (.first ((n.old _).extra _)) (in_next _) (.right .given)
  apply Proof.assumeThat
  exact stepThrough ((n.old _).extra _) (.right .given)

def unionOmega : Strong h (hasUnion omega) := by
  apply showsUnion omega_in
  apply Proof.generalize
  apply Proof.assumeThat
  apply Proof.both
  · apply Proof.assumeThat
    apply showsThrough (x := successor head)
    · exact next_in (old_number (.right .given))
    · exact in_omega (next_number (old_number (.right .given)))
    exact in_next _
  apply Proof.assumeThat
  apply Proof.useWitness (.right .given)
  exact in_omega (allSmall (.left (.right .given)) (.right (.right (.right .given))))

def unionAt (d : Strong h (domain a)) : Strong h (hasUnion a) := by
  apply Proof.split d
  · apply Proof.split (decompose (.right .given))
    · exact replaceUnion unionEmpty (.reverse (.right .given))
    apply Proof.useWitness (.right .given)
    unfold raise
    rw [sub_hasUnion]
    exact replaceUnion (unionNext (.left (.right .given))) (.reverse (.right (.right .given)))
  exact replaceUnion unionOmega (.reverse (.right .given))

def proves_union : Proves true SetLanguage.union := by
  apply Proof.generalize
  apply Proof.assumeThat
  exact unionAt (.right .given)

end FiniteProof

end ReasonProblem.Diagrams.Reflection
