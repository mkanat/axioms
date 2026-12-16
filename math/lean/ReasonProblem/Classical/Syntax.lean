import ReasonProblem.Logic.Source
import ReasonProblem.Logic.Examples

/-! A conventional proof is input to a translation. Its additional
initial lines never become rules of the direct calculus. -/
namespace ReasonProblem.Written.ClassicalProof
open Claim Script
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

abbrev Formula (V : Type) (t : Kind) := Claim Closed V t

/-- The arithmetic Hilbert calculus of Source with one additional
schema. There are no predicate parameters. -/
inductive PA : {V : Type} → {s : Kind} → Formula V s → Type 1 where
  | initial : Initial a → PA a
  | remove (a : Formula V t) : PA (.give (deny (deny a)) a)
  | apply : PA (.give a b) → PA a → PA b
  | close : PA p → PA (.all p)

variable {V W : Type} {s t u v : Kind} {p : Formula V t}

def PA.ofDirect : {V : Type} → {s : Kind} → {p : Formula V s} → Source p → PA p
  | _,_,_,.start a => .initial a
  | _,_,_,.use f x => .apply (ofDirect f) (ofDirect x)
  | _,_,_,.close f => .close (ofDirect f)

def PA.ofBook (d : Book yes p) : PA p := ofDirect d.discharge

/-- A relative double negation. D is the conclusion at which we
intend to stop using the translated information. -/
def twice (d : Formula V u) (a : Formula V s) := give (give a d) d

def shape (u : Kind) : Kind → Kind
  | .unit => .give (.give .unit u) u
  | .num => .num
  | .give s t => .give (shape u s) (shape u t)
  | .both s t => .give (.give (.both (shape u s) (shape u t)) u) u
  | .choice s t => .give (.give (.choice (shape u s) (shape u t)) u) u

def change : {V : Type} → {u s : Kind} → Formula V u → Formula V s → Formula V (shape u s)
  | _,_,_,d,.empty => twice d .empty
  | _,_,_,d,.eq x y => twice d (.eq x y)
  | _,_,_,_,.test i _ => Empty.elim i
  | _,_,_,d,.both a b => twice d (.both (change d a) (change d b))
  | _,_,_,d,.either a b => twice d (.either (change d a) (change d b))
  | _,_,_,d,.give a b => .give (change d a) (change d b)
  | _,_,_,d,.all a => .all (change (weaken d) a)
  | _,_,_,d,.witness a => twice d (.witness (change (weaken d) a))

theorem sub_change (σ : V → Expr W) (d : Formula V u) (a : Formula V s) :
    sub σ (change d a) = change (sub σ d) (sub σ a) := by
  induction a generalizing W with
  | empty | eq => rfl
  | test i => exact Empty.elim i
  | both _ _ h k =>
    exact congrArg (twice _) (congrArg₂ both (h σ d) (k σ d))
  | either _ _ h k =>
    exact congrArg (twice _) (congrArg₂ either (h σ d) (k σ d))
  | give _ _ h k => exact congrArg₂ give (h σ d) (k σ d)
  | all a ih =>
    have e := ih (Expr.under σ) (weaken d)
    rw [sub_weaken] at e
    exact congrArg all e
  | witness a ih =>
    have e := ih (Expr.under σ) (weaken d)
    rw [sub_weaken] at e
    exact congrArg (twice _) (congrArg witness e)

theorem later (d : Formula V u) (a : Formula V s) :
    weaken (change d a) = change (weaken d) (weaken a) :=
  sub_change _ d a

theorem instance_at (d : Formula V u) (a : Formula (Option V) s) (x : Expr V) :
    put (change (weaken d) a) x = change d (put a x) := by
  have e := sub_change (Expr.plug x) (weaken d) a
  exact e.trans (congrArg (fun b => change b (put a x)) (put_weaken d x))

theorem at_next (d : Formula V u) (a : Formula (Option V) s) :
    following (change (weaken d) a) = change (weaken d) (following a) := by
  have e := sub_change Expr.advance (weaken d) a
  have h : sub Expr.advance (weaken d) = weaken d :=
    combine d (υ := Expr.shift) fun _ => rfl
  exact e.trans (congrArg (fun b => change b (following a)) h)

end ReasonProblem.Written.ClassicalProof
