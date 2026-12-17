import ReasonProblem.Diagrams.NoSingleton

/-! An explicit failure of Replacement for a formula with a parameter. Give the
only input in one the value one. Its image would have one as its only member.
-/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace FiniteProof
open Sign

variable {V : Type} {h : Claim V} {x : Expr V}

def oneMap : Claim V :=
  .any (.imp (domain head) (.imp (member head one)
    (.both (.ex (.both (domain head) (.eq head one)))
      (.any (.imp (domain head) (.any (.imp (domain head)
        (.imp (.eq (up head) one) (.imp (.eq head one) (.eq (up head) head))))))))))

def constant_one : Show h oneMap := by
  apply Proof.generalize
  apply Proof.assumeThat
  apply Proof.assumeThat
  apply Proof.both
  · exact .exhibit one (.both one_in .same)
  apply Proof.generalize
  apply Proof.assumeThat
  apply Proof.generalize
  apply Proof.assumeThat
  apply Proof.assumeThat
  apply Proof.assumeThat
  exact .trans (.right (.left .given)) (.reverse (.right .given))

def output (y : Expr V) : Claim V :=
  .ex (.both (domain head) (.both (member head one) (.eq (up y) one)))

def imageOne (x : Expr V) : Claim V :=
  .any (.imp (domain head) (iffOf (member head (up x)) (output head)))

def no_image (a : Show h (domain x)) (k : Show h (imageOne x)) : Show h .ff := by
  have v := (Proof.specialize one k).applyTo one_in
  have w := (Proof.specialize empty k).applyTo zero_in
  change Show h (iffOf (member one (replace (plug one) (up x))) (output one)) at v
  change Show h (iffOf (member empty (replace (plug empty) (up x))) (output empty)) at w
  rw [up_put] at v w
  have e := v.right.applyTo (.exhibit empty (.both zero_in (.both in_one .same)))
  exact .useWitness (w.left.applyTo (least a e)) (apart_one (.right (.right (.right .given))))

def refute_replacement : Proves false (SetLanguage.deny SetLanguage.constantImage) := by
  apply refute
  let p := translate SetLanguage.constantImage
  have d : Show p p := .given
  have a := (Proof.specialize one d).applyTo one_in
  have b := (Proof.specialize one a).applyTo one_in
  apply Proof.useWitness (b.applyTo constant_one)
  exact no_image (.left (.right .given)) (.right (.right .given))

end FiniteProof

end ReasonProblem.Diagrams.Reflection
