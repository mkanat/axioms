import ReasonProblem.Classical.Requests

/-! Example using the additional schema. For any formula classical
arithmetic proves that a correct 1 or 0 exists. For an elementary
formula we can transform this very proof into a finite computation. -/
namespace ReasonProblem.Written.ClassicalProof
open Claim Script
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false
variable {V W : Type} {s t u v w : Kind} {d : Formula V u}
  {a : Formula V s} {b : Formula V t} {h : Formula V v} {c : Formula V w}
open Current

def excludes (a : Formula V s) : Book yes (deny (deny (split a))) :=
  .assumeThat (.applyTo (.right .given) (.second (.assumeThat
    (.applyTo (.right (.left .given)) (.first (.right .given))))))

def excluded (a : Formula V s) : PA (split a) :=
  .apply (.remove _) (.ofBook (excludes a))

def result (a : Formula V s) :=
  either (both (weaken a) (.eq (.var none) (.step .base)))
    (both (deny (weaken a)) (.eq (.var none) .base))

def choice (a : Formula V s) : Book (split a) (.witness (result a)) := by
  apply Book.casesOnEither .given
  · apply Book.exhibit (.step .base)
    apply Book.first
    apply Book.pair _ (.same _)
    change Book _ (put (weaken a) _)
    rw [put_weaken]
    exact .right .given
  apply Book.exhibit .base
  apply Book.second
  apply Book.pair _ (.same _)
  change Book _ (deny (put (weaken a) .base))
  rw [put_weaken]
  exact .right .given

def decidesClassically (p : Unary s) : PA (.all (.witness (result p))) :=
  .close ((excluded p).through (choice p))

def Elementary.sub (σ : V → Expr W) :
    {t : Kind} → {p : Formula V t} → Elementary p → Elementary (Claim.sub σ p)
  | _,_,.empty => .empty
  | _,_,.eq _ _ => .eq _ _
  | _,_,.both l r => .both (l.sub σ) (r.sub σ)
  | _,_,.either l r => .either (l.sub σ) (r.sub σ)
  | _,_,.give l r => .give (l.sub σ) (r.sub σ)

def condition (e : Elementary a) : Elementary (result a) :=
  let f := e.sub Expr.shift
  .either (.both f (.eq _ _)) (.both (.give f .empty) (.eq _ _))

def test (p : Unary s) (e : Elementary p) :=
  extract (condition e).ready (decidesClassically p)

theorem returning {p : Unary s} (x y : Count)
    (h : trueAt noRoles (bind (bind absent x) y) (result p)) :
    (trueAt noRoles (bind absent x) p ∧ y = next zero) ∨
    (¬trueAt noRoles (bind absent x) p ∧ y = zero) := by
  have g := truth_weaken noRoles (bind absent x) p y
  exact Or.imp (fun t => ⟨g.mp t.1,t.2⟩) (fun t => ⟨fun a => t.1 (g.mpr a),t.2⟩) h

theorem test_result (p : Unary s) (e : Elementary p) (x : Count) :
    (trueAt noRoles (bind absent x) p ∧ eval (test p e) x = next zero) ∨
    (¬trueAt noRoles (bind absent x) p ∧ eval (test p e) x = zero) :=
  returning x _ (Written.solves (solves (condition e).ready (decidesClassically p)) x)

open Examples Reading
def askBase := decidesClassically isBase
def baseMarks := pack (Parse.book closed askBase)
def sample : Positive (result isBase) := .simple (condition (.eq _ _))

theorem sample_ok : Parse.compile sample baseMarks =
    some (extract sample.ready askBase) := Parse.compiles _ _

end ReasonProblem.Written.ClassicalProof
