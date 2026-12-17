import ReasonProblem.Diagrams.PredecessorInduction

/-! A numerical name is either the empty set or exactly one successor of an
earlier numerical name. The decomposition requires inspection of the last step
only. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace FiniteProof
open Sign

variable {V : Type} {h : Claim V} {x y u v : Expr V} {m : Bool}

def stepName (x : Expr V) :=
  Claim.ex (.both (number head) (.eq (up x) (successor head)))

def showsStep (a : Proof order m h (number y)) (k : Proof order m h (.eq x (successor y))) :
    Proof order m h (stepName x) := by
  apply Proof.exhibit y
  change Proof order m h (.both (number y) (.eq (replace (plug y) (up x)) (successor y)))
  rw [up_put]
  exact .both a k

theorem step_shift (x : Expr V) : raise (stepName x) = stepName (up x) := by
  change Claim.ex (.both (number head) (.eq (replace (under shift) (up x)) (successor head))) = _
  rw [replace_up]
  rfl

def nonzero (d : Proof order m h (before empty x)) : Proof order m h (stepName x) := by
  apply Proof.split (Proof.inspect _ d)
  · apply Proof.useWitness (.right .given)
    rw [step_shift]
    apply showsStep (y := head)
    · exact .first (.reverse (.left (.unpair (.right .given))))
    exact .right (.unpair (.right .given))
  apply Proof.useWitness (.right .given)
  apply Proof.useWitness (.right .given)
  rw [step_shift,step_shift]
  apply showsStep (y := head)
  · exact .second (Proof.move (.left (.right .given))
      (.reverse (.left (.unpair (.right (.right .given))))) .same)
  exact .right (.unpair (.right (.right .given)))

def decompose (n : Proof order m h (number x)) :
    Proof order m h (.alt (.eq x empty) (stepName x)) :=
  .split n (.first (.right .given)) (.second (nonzero (.right .given)))

def lowerNumber (n : Proof order m h (number (successor x))) : Proof order m h (number x) := by
  apply Proof.split n
  · exact .contradiction (.apart (.reverse (.left (.unpair (.right .given)))))
  apply Proof.split (split_successor (.right .given))
  · exact .first (.reverse (.right .given))
  exact .second (.right .given)

end FiniteProof

end ReasonProblem.Diagrams.Reflection
