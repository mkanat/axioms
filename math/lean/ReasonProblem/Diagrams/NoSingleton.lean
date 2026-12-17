import ReasonProblem.Diagrams.Schemes

/-! A set containing one must contain zero. This obstruction already gives
explicit proofs of the negations of Pairing and one instance of Separation. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace FiniteProof
open Sign

variable {V : Type} {h : Claim V} {x : Expr V}

def one : Expr V := successor empty

def one_number : Show h (number one) := next_number zero_number
def one_in : Show h (domain one) := .first one_number
def in_one : Show h (member empty one) := in_next empty

def apart_one (d : Show h (.eq empty one)) : Show h .ff := .apart (.left (.unpair d))

def one_inhabited : Show h (inhabited one) := .exhibit empty (.both zero_in in_one)

def refute {p : Formula Empty} (d : Show (translate p) .ff) :
    Proves false (SetLanguage.deny p) := .assumeThat (.pass (.right .given) d)

def singletonOne (x : Expr V) : Claim V :=
  .any (.imp (domain head)
    (iffOf (member head (up x)) (.alt (.eq head one) (.eq head one))))

def no_singleton (a : Show h (domain x)) (k : Show h (singletonOne x)) : Show h .ff := by
  have v := (Proof.specialize one k).applyTo one_in
  have w := (Proof.specialize empty k).applyTo zero_in
  change Show h (iffOf (member one (replace (plug one) (up x)))
    (.alt (.eq one one) (.eq one one))) at v
  change Show h (iffOf (member empty (replace (plug empty) (up x)))
    (.alt (.eq empty one) (.eq empty one))) at w
  rw [up_put] at v w
  have m := v.right.applyTo (.first .same)
  exact .split (w.left.applyTo (least a m)) (apart_one (.right .given)) (apart_one (.right .given))

def refute_pair : Proves false (SetLanguage.deny SetLanguage.pairing) := by
  apply refute
  have d : Show (translate SetLanguage.pairing) (translate SetLanguage.pairing) := .given
  have a := (Proof.specialize one d).applyTo one_in
  have b := (Proof.specialize one a).applyTo one_in
  apply Proof.useWitness b
  exact no_singleton (.left (.right .given)) (.right (.right .given))

def separated (x : Expr V) : Claim V :=
  .any (.imp (domain head)
    (iffOf (member head (up x)) (.both (member head omega) (inhabited head))))

def no_separated (a : Show h (domain x)) (k : Show h (separated x)) : Show h .ff := by
  have v := (Proof.specialize one k).applyTo one_in
  have w := (Proof.specialize empty k).applyTo zero_in
  change Show h (iffOf (member one (replace (plug one) (up x)))
    (.both (member one omega) (inhabited one))) at v
  change Show h (iffOf (member empty (replace (plug empty) (up x)))
    (.both (member empty omega) (inhabited empty))) at w
  rw [up_put] at v w
  have e := v.right.applyTo (.both (in_omega one_number) one_inhabited)
  exact nothing_in_empty (w.left.applyTo (least a e)).right

def refute_separation : Proves false (SetLanguage.deny SetLanguage.nonemptyPart) := by
  apply refute
  let p := translate SetLanguage.nonemptyPart
  have d : Show p p := .given
  have h := (Proof.specialize omega d).applyTo omega_in
  apply Proof.useWitness h
  exact no_separated (.left (.right .given)) (.right (.right .given))

end FiniteProof

end ReasonProblem.Diagrams.Reflection
