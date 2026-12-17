import ReasonProblem.Diagrams.SuccessorOrder

/-! In the ordinal reading every available subset of a numeral belongs to its
successor, and conversely. Subsets range over the interpreted domain. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace FiniteProof
open Sign

variable {V W : Type} {h : Claim V} {x y z : Expr V}

theorem sub_atMost (f : V → Expr W) (x y : Expr V) :
    sub f (atMost x y) = atMost (replace f x) (replace f y) := by
  change Claim.any (.imp (domain head) (.imp (member head (replace (under f) (up x)))
    (member head (replace (under f) (up y))))) = _
  rw [replace_up,replace_up]
  rfl

def carry (d : Strong h (atMost x y)) (k : Strong h (domain z))
    (m : Strong h (member z x)) : Strong h (member z y) := by
  have g := (Proof.specialize z d).applyTo k
  change Strong h (.imp (member z (replace (plug z) (up x)))
    (member z (replace (plug z) (up y)))) at g
  rw [up_put,up_put] at g
  exact g.applyTo m

def smallerSubset (n : Strong h (number y)) (m : Strong h (member x y)) :
    Strong h (atMost x y) := by
  apply Proof.generalize
  apply Proof.assumeThat
  apply Proof.assumeThat
  exact transit ((n.old _).extra _) (.right .given) ((m.old _).extra _)

def subsetStep (i : Strong h (number z)) (n : Strong h (number y))
    (d : Strong h (atMost x y)) (e : Strong h (.eq x (successor z))) :
    Strong h (member x (successor y)) := by
  have p := carry d (.first i) (Proof.asMember (in_next z) .same e.reverse)
  exact .first (Proof.move (raiseBoth (numerical n p)) e.reverse .same)

def subsetMember (b : Strong h (domain x)) (n : Strong h (number y))
    (d : Strong h (atMost x y)) : Strong h (member x (successor y)) := by
  apply Proof.split b
  · apply Proof.split (decompose (.right .given))
    · apply Proof.asMember _ (.reverse (.right .given)) .same
      exact .first (numerical (next_number ((n.extra _).extra _))
        (least (next_in ((n.extra _).extra _)) (in_next _)))
    apply Proof.useWitness (.right .given)
    have l := d.lift
    unfold raise at l
    rw [sub_atMost] at l
    exact subsetStep (.left (.right .given)) (((n.extra _).extra _).old _)
      (.pass (.left (.left (.left .given))) l) (.right (.right .given))
  have m := Proof.hypothesis (b := order) (m := true) h (.eq x omega)
  exact .contradiction (loop (numerical (n.extra _) (carry (d.extra _) (.first (n.extra _))
    (Proof.asMember (in_omega (n.extra _)) .same m.reverse))))

def internalPower (n : Strong h (number y)) (b : Strong h (domain x)) :
    Strong h (iffOf (member x (successor y)) (atMost x y)) := by
  apply Proof.both
  · apply Proof.assumeThat
    apply Proof.split (.applyTo (succession (n.extra _) x).left (.right .given))
    · exact smallerSubset ((n.extra _).extra _) (.right .given)
    exact contained (.right .given)
  exact .assumeThat (subsetMember (b.extra _) (n.extra _) (.right .given))

end FiniteProof

end ReasonProblem.Diagrams.Reflection
