import ReasonProblem.Logic.Arithmetic

/-! Finite instructions for using evidence. The two ways of building
a numeral are the only numerical primitives. The remaining constructors
describe how to refer to parts of a proof, reuse them and fill blanks.
There is deliberately no constructor accepting a Lean function. -/
namespace ReasonProblem.Script
open Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false

inductive Kind where
  | unit | num
  | both (l r : Kind)
  | choice (l r : Kind)
  | give (l r : Kind)

def Value : Kind → Type
  | .unit => Unit
  | .num => Count
  | .both a b => Value a × Value b
  | .choice a b => Sum (Value a) (Value b)
  | .give a b => Value a → Value b

inductive Code : Kind → Kind → Type where
  | use : Code s s
  | thenDo (p : Code s t) (q : Code t u) : Code s u
  | skip : Code s .unit
  | pair (p : Code s t) (q : Code s u) : Code s (.both t u)
  | left : Code (.both s t) s
  | right : Code (.both s t) t
  | first (p : Code s t) : Code s (.choice t u)
  | second (q : Code s u) : Code s (.choice t u)
  | branch (test : Code s (.choice t u))
      (p : Code (.both s t) v) (q : Code (.both s u) v) : Code s v
  | keep (p : Code (.both s t) u) : Code s (.give t u)
  | fill (p : Code s (.give t u)) (q : Code s t) : Code s u
  | base : Code s .num
  | step (p : Code s .num) : Code s .num
  | repeatOn (n : Code s .num) (z : Code s t)
      (f : Code (.both s (.both .num t)) t) : Code s t

def eval : {s t : Kind} → Code s t → Value s → Value t
  | _,_,.use, x => x
  | _,_,.thenDo p q, x => eval q (eval p x)
  | _,_,.skip, _ => ()
  | _,_,.pair p q, x => (eval p x,eval q x)
  | _,_,.left, x => x.1
  | _,_,.right, x => x.2
  | _,_,.first p, x => Sum.inl (eval p x)
  | _,_,.second q, x => Sum.inr (eval q x)
  | _,_,.branch test p q, x =>
    Sum.elim (fun a => eval p (x,a)) (fun b => eval q (x,b)) (eval test x)
  | _,_,.keep p, x => fun y => eval p (x,y)
  | _,_,.fill p q, x => eval p x (eval q x)
  | _,_,.base, _ => zero
  | _,_,.step p, x => next (eval p x)
  | _,_,.repeatOn n z f, x =>
    Attach.recOn (eval z x) (fun i y => eval f (x,(i,y))) (eval n x)

namespace Code
variable {s : Kind}

def atValue (n : Count) : Code s .num :=
  Attach.iterate Code.base Code.step n

theorem literal (n : Count) (x : Value s) : eval (atValue n) x = n :=
  Attach.rigid (fun m => eval (atValue m) x) rfl (fun _ => rfl) n

def plus (p q : Code s .num) : Code s .num :=
  .repeatOn p q (.step (.thenDo .right .right))

def times (p q : Code s .num) : Code s .num :=
  .repeatOn p .base (plus (.thenDo .left q) (.thenDo .right .right))

theorem sum (p q : Code s .num) (x : Value s) :
    eval (plus p q) x = Current.plus (eval p x) (eval q x) :=
  (Attach.unique_rec (eval q x) (fun _ => next)
    (fun y => Current.plus y (eval q x)) rfl (fun _ => rfl) (eval p x)).symm

theorem product (p q : Code s .num) (x : Value s) :
    eval (times p q) x = Current.times (eval p x) (eval q x) :=
  (Attach.unique_rec zero
    (fun i y => eval (s := .both s (.both .num .num)) (plus (.thenDo .left q) (.thenDo .right .right)) (x,(i,y)))
    (fun y => Current.times y (eval q x)) rfl
    (fun i => (sum (s := .both s (.both .num .num)) (.thenDo .left q) (.thenDo .right .right)
      (x,(i,Current.times i (eval q x)))).symm) (eval p x)).symm

end Code
end ReasonProblem.Script
