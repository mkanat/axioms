import ReasonProblem.Classical.Decisions

/-! Recover an unaltered conclusion by choosing it as the relative
answer. Implication needs a test of its antecedent. Existentials need
no test and supply their own numerical witnesses. -/
namespace ReasonProblem.Written.ClassicalProof
open Claim Script
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false
variable {V W : Type} {s t u v w : Kind} {d : Formula V u}
  {a : Formula V s} {b : Formula V t} {h : Formula V v} {c : Formula V w}

structure Preserves (d : Formula V u) (a : Formula V s) where
  forward : Book a (change d a)
  backward : Book (change d a) (twice d a)

def literal (d : Formula V u) (x y : Expr V) : Preserves d (.eq x y) :=
  ⟨enter d .given,.given⟩

def absurdity (d : Formula V u) : Preserves d .empty :=
  ⟨enter d .given,.given⟩

def joinPair (p : Book h (twice d a)) (q : Book h (twice d b)) :
    Book h (twice d (.both a b)) :=
  bindTwice p (bindTwice (.thenShow (.left .given) q)
    (enter d (.pair (.right (.left .given)) (.right .given))) (collapse d _)) (collapse d _)

def Preserves.both (p : Preserves d a) (q : Preserves d b) : Preserves d (.both a b) :=
  ⟨enter d (.pair (.thenShow (.left .given) p.forward) (.thenShow (.right .given) q.forward)),
   bindTwice .given (joinPair (.thenShow (.left (.right .given)) p.backward)
     (.thenShow (.right (.right .given)) q.backward)) (collapse d _)⟩

def Preserves.either (p : Preserves d a) (q : Preserves d b) : Preserves d (.either a b) :=
  ⟨enter d (.casesOnEither .given
    (.first (.thenShow (.right .given) p.forward))
    (.second (.thenShow (.right .given) q.forward))),
   casesProved .given
     (push (.first .given) (.thenShow (.right .given) p.backward))
     (push (.second .given) (.thenShow (.right .given) q.backward)) (collapse d _)⟩

def Preserves.give (p : Preserves d a) (q : Preserves d b) (test : Decides a) :
    Preserves d (.give a b) :=
  ⟨.assumeThat (bindTwice (.thenShow (.right .given) p.backward)
    (.thenShow (.applyTo (.left (.left .given)) (.right .given)) q.forward) (stable d _)),
   along test
    (push (.assumeThat (.left .given)) (.thenShow
      (.applyTo (.left .given) (.thenShow (.right .given) p.forward)) q.backward))
    (enter d (.assumeThat (.impossible
      (.applyTo (.right (.left .given)) (.right .given)))))⟩

def Preserves.witness {p : Formula (Option V) s} (e : Preserves d.weaken p) :
    Preserves d (.witness p) := by
  have step {t : Kind} (f : Formula (Option V) t) :
      Book f (weaken (.witness f)) :=
    Book.exhibit (.var none) (p := sub (Expr.under Expr.shift) f)
      (by rw [Claim.recover]; exact .given)
  constructor
  · apply enter
    apply Book.openWitness .given
    exact .thenShow (.thenShow (.right .given) e.forward) (step _)
  refine openProved .given ?_ (collapse d _)
  exact push (step _) (.thenShow (.right .given) e.backward)

def Preserves.obtain (e : Preserves a a) (g : Uniform a) : Book yes a :=
  .applyTo (.thenShow (Uniform.atSelf g a) e.backward) (.assumeThat (.right .given))

end ReasonProblem.Written.ClassicalProof
