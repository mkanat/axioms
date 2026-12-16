import ReasonProblem.Classical.Syntax

/-! Every translated conclusion can absorb a double negation relative
to the chosen answer. All combinators here build Book proofs. -/
namespace ReasonProblem.Written.ClassicalProof
open Claim Script
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false
variable {V W : Type} {s t u v w : Kind} {d : Formula V u}
  {a : Formula V s} {b : Formula V t} {h : Formula V v} {c : Formula V w}

abbrev Stable (d : Formula V u) (a : Formula V s) := Book (twice d a) a

def enter (d : Formula V u) (e : Book h a) : Book h (twice d a) :=
  .assumeThat (.applyTo (.right .given) (.thenShow (.left .given) e))

def nextTo (e : Book h d) (a : Formula V s) : Book h (twice d a) :=
  .assumeThat (.thenShow (.left .given) e)

def recoverAnswer (e : Book h (twice d .empty)) : Book h d :=
  .applyTo e (.assumeThat (.impossible (.right .given)))

def push (f : Book a b) (e : Book h (twice d a)) : Book h (twice d b) :=
  .assumeThat (.applyTo (.thenShow (.left .given) e)
    (.assumeThat (.applyTo (.right (.left .given)) (.thenShow (.right .given) f))))

def collapse (d : Formula V u) (a : Formula V s) : Stable d (twice d a) :=
  .assumeThat (.applyTo (.left .given)
    (.assumeThat (.applyTo (.right .given) (.right (.left .given)))))

def bindTwice (e : Book h (twice d a)) (f : Book (.both h a) b) (z : Stable d b) :
    Book h b :=
  .thenShow (.assumeThat (.applyTo (.thenShow (.left .given) e)
    (.assumeThat (.applyTo (.right (.left .given))
      (.thenShow (.pair (.left (.left .given)) (.right .given)) f))))) z

def liftGive (a : Formula V s) (z : Stable d b) : Stable d (.give a b) :=
  .assumeThat (bindTwice (.left .given)
    (.applyTo (.right .given) (.right (.left .given))) z)

def liftAll {p : Formula (Option V) t} (z : Stable (weaken d) p) :
    Stable d (.all p) :=
  .generalize (.thenShow (push (d := weaken d) (a := weaken (.all p))
    (.fresh (p := p) .given) .given) z)

def stable : {V : Type} → {u s : Kind} → (d : Formula V u) → (a : Formula V s) →
    Stable d (change d a)
  | _,_,_,d,.empty => collapse d _
  | _,_,_,d,.eq _ _ => collapse d _
  | _,_,_,_,.test i _ => Empty.elim i
  | _,_,_,d,.both _ _ => collapse d _
  | _,_,_,d,.either _ _ => collapse d _
  | _,_,_,d,.give a b => liftGive (change d a) (stable d b)
  | _,_,_,d,.all a => liftAll (stable (weaken d) a)
  | _,_,_,d,.witness _ => collapse d _

def fromAnswer (a : Formula V s) (e : Book h d) : Book h (change d a) :=
  .thenShow (nextTo e _) (stable d a)

def remove (d : Formula V u) (a : Formula V s) :
    Book h (change d (.give (deny (deny a)) a)) := by
  change Book h (.give (.give (.give (change d a) (twice d .empty))
    (twice d .empty)) (change d a))
  apply Book.assumeThat
  refine .thenShow (.assumeThat ?_) (stable d a)
  apply recoverAnswer
  exact .applyTo (.right (.left .given)) (.assumeThat
    (nextTo (.applyTo (.right (.left .given)) (.right .given)) .empty))

end ReasonProblem.Written.ClassicalProof
