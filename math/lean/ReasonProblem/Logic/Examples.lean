import ReasonProblem.Logic.Extraction
import ReasonProblem.Logic.Consequence

/-! These are finite proof trees in Book. They cannot cite the proofs
of the same statements in Arithmetic or appeal to their soundness. -/
namespace ReasonProblem.Written
open Current Script Claim
variable {V : Type} {R : Kind → Type} {s : Kind} {h : Claim R V s}

namespace Book
variable {x y z : Expr V}

def reverseEq (d : Book h (.eq x y)) : Book h (.eq y x) := by
  let p : Claim R (Option V) .unit := .eq (.var none) (x.sub Expr.shift)
  have e (t : Expr V) : put p t = .eq t x :=
    congrArg (Claim.eq t) (Expr.plug_shift x t)
  rw [← e y]
  apply Book.replace p d
  rw [e x]
  exact .same _

def chain (d : Book h (.eq x y)) (f : Book h (.eq y z)) : Book h (.eq x z) := by
  let p : Claim R (Option V) .unit := .eq (x.sub Expr.shift) (.var none)
  have e (t : Expr V) : put p t = .eq x t :=
    congrArg (fun w => Claim.eq w t) (Expr.plug_shift x t)
  rw [← e z]
  apply Book.replace p f
  rw [e y]
  exact d

def stepEq (d : Book h (.eq x y)) : Book h (.eq (.step x) (.step y)) := by
  let p : Claim R (Option V) .unit :=
    .eq (.step (x.sub Expr.shift)) (.step (.var none))
  have e (t : Expr V) : put p t = .eq (.step x) (.step t) :=
    congrArg (fun w => Claim.eq (.step w) (.step t)) (Expr.plug_shift x t)
  rw [← e y]
  apply Book.replace p d
  rw [e x]
  exact .same _

end Book

namespace Examples

def x : Expr (Option V) := .var none
def y : Expr (Option (Option V)) := .var (some none)

def atEnd : Book h (.all (.eq (.add x .base) x)) :=
  .induct (.compute (.addBase .base))
    (.chain (.compute (.addStep x .base)) (.stepEq (.right .given)))

def move : Book h (.all (.all (.eq (.add x (.step y)) (.step (.add x y))))) :=
  .generalize (.induct
    (.chain (.compute (.addBase (.step x))) (.stepEq (.reverseEq (.compute (.addBase x)))))
    (.chain (.compute (.addStep x (.step y)))
      (.stepEq (.chain (.right .given) (.reverseEq (.compute (.addStep x y)))))))

def endAt (a : Expr V) : Book h (.eq (.add a .base) a) :=
  .specialize a (p := .eq (.add x .base) x) atEnd

def moveAt (a b : Expr V) : Book h (.eq (.add a (.step b)) (.step (.add a b))) := by
  let q : Claim R (Option (Option V)) .unit := .eq (.add x (.step y)) (.step (.add x y))
  let r : Claim R (Option V) .unit :=
    .eq (.add x (.step (b.sub Expr.shift))) (.step (.add x (b.sub Expr.shift)))
  have u : Book h (.all r) := .specialize b (p := .all q) move
  have g := Book.specialize a (p := r) u
  change Book h (.eq (.add a (.step ((b.sub Expr.shift).sub (Expr.plug a))))
    (.step (.add a ((b.sub Expr.shift).sub (Expr.plug a))))) at g
  rw [Expr.plug_shift] at g
  exact g

end Examples
end ReasonProblem.Written

namespace ReasonProblem.Written.Examples
open Script Current Claim
variable {V : Type} {R : Kind → Type} {s : Kind} {h : Claim R V s}

def commute : Book h (.all (.all (.eq (.add x y) (.add y x)))) :=
  .generalize (.induct
    (.chain (.compute (.addBase x)) (.reverseEq (endAt x)))
    (.chain (.compute (.addStep x y))
      (.chain (.stepEq (.right .given)) (.reverseEq (moveAt y x)))))

def commuteProof : TheoremOf (.all (.all (.eq (.add x y) (.add y x)))) := commute

theorem from_one_proof (a b : Count) : plus a b = plus b a := proven commuteProof b a

def half : Claim R (Option (Option V)) (.choice .unit .unit) :=
  .either (.eq y (.add x x)) (.eq y (.step (.add x x)))

def halfProof : TheoremOf (.all (.witness half)) := by
  apply Book.induct
  · exact .exhibit .base (.first (.reverseEq (.compute (.addBase .base))))
  apply Book.openWitness (.right .given)
  apply Book.casesOnEither (.right .given)
  · exact .exhibit x (.second (.stepEq (.right .given)))
  exact .exhibit (.step x) (.first
    (.chain (.stepEq (.right .given))
      (.reverseEq (.chain (.compute (.addStep x (.step x))) (.stepEq (moveAt x x))))))

def halve := solution halfProof

theorem halves (n : Count) :
    let a := eval halve n
    n = plus a a ∨ n = next (plus a a) :=
  solves halfProof n

theorem at_five :
    let two := next (next zero)
    let five := next (plus two two)
    content (run halve (.num five)).1 = two := by
  intro two five
  exact (answer halve _).trans rfl

end ReasonProblem.Written.Examples

namespace ReasonProblem.Written.Examples
open Script Current Claim

def isBase : Unary .unit := .eq x .base

def isBaseProof : TheoremOf (.all (.either isBase isBase.deny)) :=
  .induct (.first (.same _)) (.second (.assumeThat (.apart (.right .given))))

theorem no_capture_proof (d : TheoremOf (.all (.all (.eq y x)))) : False :=
  Arithmetic.no_zero zero (proven d zero (next zero)).symm

def evenOrOdd : Code .num .num :=
  .branch (.thenDo (instanceCode halfProof) .right) .base (.step .base)

theorem parity (n : Count) :
    let a := eval halve n
    (n = plus a a ∧ eval evenOrOdd n = zero) ∨
      (n = next (plus a a) ∧ eval evenOrOdd n = next zero) := by
  let q := eval (instanceCode halfProof) n
  have h : Sum.elim (fun _ => n = plus q.1 q.1) (fun _ => n = next (plus q.1 q.1))
      q.2 := instance_ok halfProof n
  have val : eval evenOrOdd n = Sum.elim (fun _ => zero) (fun _ => next zero) q.2 := rfl
  rw [val]
  cases e : q.2 with
  | inl => rw [e] at h; exact .inl ⟨h,rfl⟩
  | inr => rw [e] at h; exact .inr ⟨h,rfl⟩

theorem impossibleResult (x : Count) (r : Run halve (.num x) (.num x)) :
    x = zero := by
  have h : x = plus x x ∨ x = next (plus x x) := solves_run halfProof x r
  cases h with
  | inl eq => exact Arithmetic.plus_cancel x (eq.symm.trans (Arithmetic.end_plus x).symm)
  | inr eq => exact (Arithmetic.not_later x x ((Arithmetic.move x x).trans eq.symm)).elim

end ReasonProblem.Written.Examples
