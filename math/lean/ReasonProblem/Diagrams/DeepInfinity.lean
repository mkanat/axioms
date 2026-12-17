import ReasonProblem.Diagrams.SetSentences

/-! Closed derivations of the translated Empty Set and Infinity axioms. Neither
proof uses a structural induction step, a set-existence rule or any predicate
quantifier. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace FiniteProof
open Sign

variable {V : Type} {h : Claim V}

def emptiness : Show h (.any (.imp (domain head) (no (member head empty)))) :=
  .generalize (.assumeThat (.assumeThat (empty_set (.right .given))))

def proves_empty : Proves false SetLanguage.emptySet := by
  apply Proof.exhibit empty
  exact .both zero_in emptiness

def zero_member : Show h (member empty omega) := in_omega zero_number

def stepAt (x : Expr V) : Claim V :=
  .any (.imp (domain head)
    (iffOf (member head (successor (up x))) (.alt (member head (up x)) (.eq head (up x)))))

def successor_correct {x : Expr V} (k : Show h (number x)) : Show h (stepAt x) := by
  apply Proof.generalize
  apply Proof.assumeThat
  have f : Show (raise h) (number (up x)) := Proof.substitute shift k
  exact succession (f.extra _) head

def proves_infinity : Proves false SetLanguage.infinity := by
  apply Proof.exhibit omega
  apply Proof.both omega_in
  apply Proof.both
  · apply Proof.exhibit empty
    exact .both zero_in (.both zero_member emptiness)
  apply Proof.generalize
  apply Proof.assumeThat
  apply Proof.assumeThat
  apply Proof.exhibit (successor head)
  apply Proof.both
  · exact next_in (old_number (.right .given))
  exact .both (in_omega (next_number (old_number (.right .given))))
    (successor_correct (old_number (.right .given)))

theorem checked_empty : Eval order Empty.elim (translate SetLanguage.emptySet) :=
  certified proves_empty

theorem checked_infinity : Eval order Empty.elim (translate SetLanguage.infinity) :=
  certified proves_infinity

end FiniteProof

end ReasonProblem.Diagrams.Reflection
