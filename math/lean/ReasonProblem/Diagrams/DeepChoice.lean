import ReasonProblem.Diagrams.DeepFoundation

/-! Choice in its internal graph formulation, with ordered pairs and the entire
domain and uniqueness tests. In this small interpretation the demand can only
arise for the empty family. -/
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

def ordered (p x y : V) : Formula V :=
  .ex (.ex (.and (paired (some none) (some (some x)) (some (some x)))
    (.and (paired none (some (some x)) (some (some y)))
      (paired (some (some p)) (some none) none))))

def applies (f x y : V) : Formula V :=
  .ex (.and (.member none (some f)) (ordered none (some x) (some y)))

def valuesBelong (a f : V) : Formula V :=
  .all (.imp (.member none (some f))
    (.ex (.and (.member none (some (some a)))
      (.ex (.and (.member none (some none)) (ordered (some (some none)) (some none) none))))))

def uniqueChoice (f x : V) : Formula V :=
  .ex (.and (.member none (some x))
    (.and (applies (some f) (some x) none)
      (.all (.imp (applies (some (some f)) (some (some x)) none) (.equal none (some none))))))

def chooses (a f : V) : Formula V :=
  .and (valuesBelong a f)
    (.all (.imp (.member none (some a)) (uniqueChoice (some f) none)))

def family (a : V) : Formula V := .all (.imp (.member none (some a)) (nonempty none))

def choice : Formula Empty :=
  .all (.imp (family none) (.ex (chooses (some none) none)))

end SetLanguage

variable {V : Type} {h : Claim V} {a x : Expr V}

def family (a : Expr V) : Claim V :=
  .any (.imp (domain head) (.imp (member head (up a)) (inhabited head)))

def trivialFamily (d : Show h (domain a)) (k : Show h (family a))
    (m : Show h (member x a)) : Show h .ff := by
  have l := Proof.specialize empty k
  change Show h (.imp (domain empty)
    (.imp (member empty (replace (plug empty) (up a))) (inhabited empty))) at l
  rw [up_put] at l
  exact nothing_in_empty ((l.applyTo zero_in).applyTo (least d m))

def proves_choice : Proves false SetLanguage.choice := by
  apply Proof.generalize
  apply Proof.assumeThat
  apply Proof.assumeThat
  apply Proof.exhibit empty
  apply Proof.both zero_in
  apply Proof.both
  · apply Proof.generalize
    apply Proof.assumeThat
    apply Proof.assumeThat
    exact .contradiction (empty_set (.right .given))
  apply Proof.generalize
  apply Proof.assumeThat
  apply Proof.assumeThat
  apply Proof.contradiction
  exact trivialFamily (.right (.left (.left (.left .given))))
    (.right (.left (.left .given))) (.right .given)

end FiniteProof

end ReasonProblem.Diagrams.Reflection
