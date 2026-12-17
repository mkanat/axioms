import ReasonProblem.Diagrams.SameMembers

/-! Prove Extensionality using just the three possible kinds of names, namely
the empty set, a nonzero ordinal and omega. Equality in the conclusion is
literal equality of the names. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace FiniteProof
open Sign

variable {V : Type} {h : Claim V} {x y : Expr V}

def distinguishEmpty (d : Strong h (sameMembers x y)) (e : Strong h (.eq x empty))
    (p : Strong h (before empty y)) : Strong h .ff :=
  empty_set (((exchange d zero_in).right.applyTo (.first p)).asMember .same e)

def distinguishOmega (d : Strong h (sameMembers x y)) (e : Strong h (.eq x omega))
    (p : Strong h (number y)) : Strong h .ff := by
  have u := Proof.asMember (in_omega p) .same e.reverse
  exact loop (numerical p ((exchange d (.first p)).left.applyTo u))

def matchingNumbers (d : Strong h (sameMembers x y)) (p : Strong h (number x))
    (q : Strong h (number y)) : Strong h (.eq x y) := by
  apply Proof.split p
  · apply Proof.split (q.extra _)
    · exact .trans (.right (.left .given)) (.reverse (.right .given))
    exact .contradiction (distinguishEmpty ((d.extra _).extra _)
      (.right (.left .given)) (.right .given))
  apply Proof.split (q.extra _)
  · exact .contradiction (distinguishEmpty (reversed ((d.extra _).extra _))
      (.right .given) (.right (.left .given)))
  exact matchingNonzero ((d.extra _).extra _) (.right (.left .given)) (.right .given)

def matchingNames (d : Strong h (sameMembers x y)) (p : Strong h (domain x))
    (q : Strong h (domain y)) : Strong h (.eq x y) := by
  apply Proof.split p
  · apply Proof.split (q.extra _)
    · exact matchingNumbers ((d.extra _).extra _) (.right (.left .given)) (.right .given)
    exact .contradiction (distinguishOmega (reversed ((d.extra _).extra _))
      (.right .given) (.right (.left .given)))
  apply Proof.split (q.extra _)
  · exact .contradiction (distinguishOmega ((d.extra _).extra _)
      (.right (.left .given)) (.right .given))
  exact .trans (.right (.left .given)) (.reverse (.right .given))

def proves_extensionality : Proves true SetLanguage.extensionality := by
  apply Proof.generalize
  apply Proof.assumeThat
  apply Proof.generalize
  apply Proof.assumeThat
  apply Proof.assumeThat
  exact matchingNames (.right .given) (.right (.left (.left .given))) (.right (.left .given))

end FiniteProof

end ReasonProblem.Diagrams.Reflection
