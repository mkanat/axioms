import ReasonProblem.Diagrams.TheFirstSingleton

/-! The ordinal reading proves the first singleton and the power set at the
empty input, with no set axioms or induction step. The same numeral supplies
both witnesses. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace FiniteProof
open Sign

variable {V : Type} {h : Claim V} {x e : Expr V}

def oneMember (x : Expr V) : Show h (iffOf (member x one) (.eq x empty)) := by
  have k := succession (h := h) (permission := false) zero_number x
  apply Proof.both
  · apply Proof.assumeThat
    apply Proof.split (.applyTo (k.left.extra _) (.right .given))
    · exact .contradiction (empty_set (.right .given))
    exact .right .given
  exact .assumeThat (.applyTo (k.right.extra _) (.second (.right .given)))

def firstAndSecond : Proves false SetProof.firstTwo := by
  apply Proof.exhibit empty
  apply Proof.both zero_in
  apply Proof.both emptiness
  apply Proof.exhibit one
  apply Proof.both (next_in zero_number)
  exact .generalize (.assumeThat (oneMember _))

def noZero {m : Bool} (d : Proof order m h (domain x)) (k : Proof order m h (no (member empty x))) :
    Proof order m h (.eq x empty) := by
  apply Proof.split d
  · apply Proof.split (.right .given)
    · exact .right .given
    exact .contradiction (.applyTo ((k.extra _).extra _) (.first (.right .given)))
  exact .contradiction (.applyTo (k.extra _) (.second (.both (.right .given) zero_number)))

def atMost (x e : Expr V) : Claim V :=
  .any (.imp (domain head) (.imp (member head (up x)) (member head (up e))))

def contained {m : Bool} (k : Proof order m h (.eq x e)) : Proof order m h (atMost x e) := by
  apply Proof.generalize
  apply Proof.assumeThat
  apply Proof.assumeThat
  exact Proof.asMember (.right .given) .same ((k.old _).extra _)

def insideZero (d : Show h (domain x)) (k : Show h (atMost x empty)) :
    Show h (.eq x empty) := by
  have m := (Proof.specialize empty k).applyTo zero_in
  change Show h (.imp (member empty (replace (plug empty) (up x))) (member empty empty)) at m
  rw [up_put] at m
  apply noZero d
  exact .assumeThat (empty_set (.applyTo (m.extra _) (.right .given)))

def powerAtZero : Proves false (.ex (.and (SetLanguage.emptyAt none)
    (.ex (.and (SetProof.single none (some none)) (SetLanguage.powerOf none (some none)))))) := by
  apply Proof.exhibit empty
  apply Proof.both zero_in
  apply Proof.both emptiness
  apply Proof.exhibit one
  apply Proof.both (next_in zero_number)
  apply Proof.both (.generalize (.assumeThat (oneMember _)))
  apply Proof.generalize
  apply Proof.assumeThat
  apply Proof.both
  · apply Proof.assumeThat
    exact contained (.applyTo (oneMember _).left (.right .given))
  apply Proof.assumeThat
  exact .applyTo (oneMember _).right (insideZero (.right (.left .given)) (.right .given))

end FiniteProof

end ReasonProblem.Diagrams.Reflection
