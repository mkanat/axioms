import ReasonProblem.Diagrams.DeepInfinity

/-! Every inhabited set in this interpretation has the empty set as a member.
This gives Foundation, and will also determine which families can demand a
choice function. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace FiniteProof
open Sign

variable {V : Type} {permission : Bool} {h : Claim V} {x y u v : Expr V}

namespace Proof
variable {b : Book} {mode : Bool} {p : Claim V}

def lift (k : Proof b mode h p) : Proof b mode (raise h) (raise p) :=
  .substitute shift k

def old (k : Proof b mode h p) (q : Claim (Option V)) :
    Proof b mode (.both (raise h) q) (raise p) := (lift k).extra q

def asNumber (k : Proof b mode h (number x)) (d : Proof b mode h (.eq x y)) :
    Proof b mode h (number y) := .rewriteAt (number head) d k

def asMember (k : Proof b mode h (member x y)) (d : Proof b mode h (.eq x u))
    (e : Proof b mode h (.eq y v)) : Proof b mode h (member u v) := by
  apply Proof.split k
  · exact .first (move (.right .given) (d.extra _) (e.extra _))
  exact .second (.both (.trans (.reverse (e.extra _)) (.left (.right .given)))
    (asNumber (.right (.right .given)) (d.extra _)))

end Proof

def inhabited (x : Expr V) : Claim V :=
  .ex (.both (domain head) (member head (up x)))

def least (a : Proof order permission h (domain x)) (k : Proof order permission h (member y x)) :
    Proof order permission h (member empty x) := by
  apply Proof.split a
  · apply Proof.split (.right .given)
    · exact .contradiction (empty_set (Proof.asMember ((k.extra _).extra _) .same (.right .given)))
    exact .first (.right .given)
  exact .second (.both (.right .given) zero_number)

def containsZero (a : Proof order permission h (domain x))
    (k : Proof order permission h (inhabited x)) :
    Proof order permission h (member empty x) :=
  .useWitness k (least (Proof.old a _) (.right (.right .given)))

def nothing_in_empty (d : Proof order permission h (inhabited empty)) :
    Proof order permission h .ff :=
  .useWitness d (empty_set (.right (.right .given)))

def proves_foundation : Proves false SetLanguage.foundation := by
  apply Proof.generalize
  apply Proof.assumeThat
  apply Proof.assumeThat
  apply Proof.exhibit empty
  apply Proof.both zero_in
  apply Proof.both
  · exact containsZero (.right (.left .given)) (.right .given)
  apply Proof.generalize
  apply Proof.assumeThat
  apply Proof.assumeThat
  exact .contradiction (empty_set (.right .given))

end FiniteProof

end ReasonProblem.Diagrams.Reflection
