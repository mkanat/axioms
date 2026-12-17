import ReasonProblem.Diagrams.OrdinalSubsets

/-! A set has a power set exactly when some set contains it. A set has a
singleton exactly when it is empty. Both scope statements are translated
sentences with finite proofs. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace FiniteProof
open Sign

namespace SetLanguage
variable {V : Type}

def isElement (x : V) : Formula V := .ex (.member (some x) none)

def powerScope : Formula Empty :=
  .all (equiv (isElement none)
    (.ex (powerOf none (some none))))

def singletonScope : Formula Empty := .all (equiv (emptyAt none) (SetProof.hasOne none))

end SetLanguage

variable {V : Type} {h : Claim V} {x e : Expr V}

def powerReading (p x : Expr V) :=
  Claim.any (.imp (domain head) (iffOf (member head (up p)) (atMost head (up x))))

def exactPower (n : Strong h (number x)) : Strong h (powerReading (successor x) x) :=
  .generalize (.assumeThat (internalPower (n.old _) (.right .given)))

def proves_powerScope : Proves true SetLanguage.powerScope := by
  apply Proof.generalize
  apply Proof.assumeThat
  apply Proof.both
  · apply Proof.assumeThat
    apply Proof.useWitness (.right .given)
    apply Proof.exhibit (successor (up head))
    apply Proof.both
    · exact next_in (allSmall (.left (.right .given)) (.right (.right .given)))
    exact exactPower (allSmall (.left (.right .given)) (.right (.right .given)))
  apply Proof.assumeThat
  apply Proof.useWitness (.right .given)
  apply Proof.exhibit head
  apply Proof.both (.left (.right .given))
  exact .applyTo (.right (.applyTo (.specialize (up head) (.right (.right .given)))
    (.right (.left (.left .given))))) (contained .same)

def emptyReading (x : Expr V) :=
  Claim.any (.imp (domain head) (no (member head (up x))))

def singletonReading (e x : Expr V) :=
  Claim.any (.imp (domain head) (iffOf (member head (up x)) (.eq head (up e))))

def identify (k : Show h (domain e)) (d : Show h (emptyReading e)) :
    Show h (.eq e empty) := by
  have m := (Proof.specialize empty d).applyTo zero_in
  change Show h (no (member empty (replace (plug empty) (up e)))) at m
  rw [up_put] at m
  exact noZero k m

def firstSingle (p : Show h (.eq e empty)) : Show h (singletonReading e one) := by
  apply Proof.generalize
  apply Proof.assumeThat
  apply Proof.both
  · apply Proof.assumeThat
    exact .trans (.applyTo (oneMember _).left (.right .given)) (.reverse ((p.old _).extra _))
  apply Proof.assumeThat
  exact .applyTo (oneMember _).right (.trans (.right .given) ((p.old _).extra _))

def alone (k : Show h (domain e)) (d : Show h (domain x))
    (s : Show h (singletonReading e x)) : Show h (emptyReading e) := by
  have g := (Proof.specialize e s).applyTo k
  have m := (Proof.specialize empty s).applyTo zero_in
  change Show h (iffOf (member e (replace (plug e) (up x))) (.eq e (replace (plug e) (up e)))) at g
  change Show h (iffOf (member empty (replace (plug empty) (up x)))
    (.eq empty (replace (plug empty) (up e)))) at m
  rw [up_put,up_put] at g m
  have p := m.left.applyTo (least d (g.right.applyTo .same))
  apply Proof.generalize
  apply Proof.assumeThat
  apply Proof.assumeThat
  exact empty_set (Proof.asMember (.right .given) .same (.reverse ((p.old _).extra _)))

def proves_singletonScope : Proves false SetLanguage.singletonScope := by
  apply Proof.generalize
  apply Proof.assumeThat
  apply Proof.both
  · apply Proof.assumeThat
    apply Proof.exhibit one
    apply Proof.both one_in
    exact firstSingle (identify (.right (.left .given)) (.right .given))
  apply Proof.assumeThat
  apply Proof.useWitness (.right .given)
  exact alone (.right (.left (.left .given))) (.left (.right .given)) (.right (.right .given))

end FiniteProof

end ReasonProblem.Diagrams.Reflection
