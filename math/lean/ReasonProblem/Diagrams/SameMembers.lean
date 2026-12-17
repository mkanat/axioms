import ReasonProblem.Diagrams.DeepNoPower

/-! Two sets with exactly the same members satisfy interchangeable membership
tests. For two successor names, testing their respective final members suffices
to distinguish them. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace FiniteProof
open Sign

variable {V : Type} {h : Claim V} {a b x y t : Expr V}

def sameMembers (x y : Expr V) : Claim V :=
  .any (.imp (domain head) (iffOf (member head (up x)) (member head (up y))))

theorem shift_matches (x y : Expr V) : raise (sameMembers x y) = sameMembers (up x) (up y) := by
  change Claim.any (.imp (domain head)
    (iffOf (member head (replace (under shift) (up x)))
      (member head (replace (under shift) (up y))))) = _
  rw [replace_up,replace_up]
  rfl

def old_matches (d : Strong h (sameMembers x y)) (p : Claim (Option V)) :
    Strong (.both (raise h) p) (sameMembers (up x) (up y)) := by
  rw [← shift_matches]
  exact d.old p

def exchange (d : Strong h (sameMembers x y)) (a : Strong h (domain t)) :
    Strong h (iffOf (member t x) (member t y)) := by
  have e := (Proof.specialize t d).applyTo a
  change Strong h (iffOf (member t (replace (plug t) (up x)))
    (member t (replace (plug t) (up y)))) at e
  rw [up_put,up_put] at e
  exact e

def reversed (d : Strong h (sameMembers x y)) : Strong h (sameMembers y x) := by
  apply Proof.generalize
  apply Proof.assumeThat
  have e := exchange (old_matches d (domain head)) (Proof.hypothesis _ _)
  exact .both e.right e.left

def matchingSteps (d : Strong h (sameMembers x y)) (i : Strong h (number a))
    (u : Strong h (.eq x (successor a))) (j : Strong h (number b))
    (v : Strong h (.eq y (successor b))) : Strong h (.eq x y) := by
  have p := (exchange d (.first i)).left.applyTo (Proof.asMember (in_next a) .same u.reverse)
  have q := (exchange d (.first j)).right.applyTo (Proof.asMember (in_next b) .same v.reverse)
  have l := numerical (next_number j) (p.asMember .same v)
  have r := numerical (next_number i) (q.asMember .same u)
  apply Proof.trans u
  apply Proof.trans _ v.reverse
  apply Proof.pair .same
  apply Proof.split (split_successor l)
  · exact .right .given
  apply Proof.split ((split_successor r).extra _)
  · exact .reverse (.right .given)
  exact .contradiction (cycle (.right (.left .given)) (.right .given))

def matchingNonzero (d : Strong h (sameMembers x y)) (p : Strong h (before empty x))
    (q : Strong h (before empty y)) : Strong h (.eq x y) := by
  apply Proof.useWitness (nonzero p)
  apply Proof.useWitness (nonzero (q.old _))
  exact matchingSteps (old_matches (old_matches d _) _)
    (.left (.right (.left .given))) (.right (.right (.left .given)))
    (.left (.right .given)) (.right (.right .given))

end FiniteProof

end ReasonProblem.Diagrams.Reflection
