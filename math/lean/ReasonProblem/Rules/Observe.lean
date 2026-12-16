import ReasonProblem.Finite.Question

/-! Instrument any written program. Its auxiliary numeral bounds the
positions it asked of a supplied numerical rule. These instructions use
the original finite grammar, including at higher reply types. -/
namespace ReasonProblem.Observe
open Current Script Quantity CollectionOrderSyntax
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

abbrev WithCost (t : Kind) := Kind.both t .num

def watched : Kind → Kind
  | .unit => .unit
  | .num => .num
  | .both s t => .both (watched s) (watched t)
  | .choice s t => .choice (watched s) (watched t)
  | .give s t => .give (watched s) (WithCost (watched t))

abbrev Out (t : Kind) := WithCost (watched t)
variable {s t u v : Kind}

def bare (x : Code s t) : Code s (WithCost t) := .pair x .base

def total (p : Code s (WithCost t)) (q : Code s .num) : Code s (WithCost t) :=
  .thenDo (.pair p q) (.pair (.thenDo .left .left)
    (.plus (.thenDo .left .right) .right))

theorem total_at (p : Code s (WithCost t)) (q : Code s .num) (x : Value s) :
    eval (total p q) x = ((eval p x).1,plus (eval p x).2 (eval q x)) :=
  congrArg (Prod.mk (eval p x).1) (Code.sum (s := .both (WithCost t) .num)
    (.thenDo .left .right) .right (eval p x,eval q x))

def dependent (a : Code s (WithCost t)) (b : Code t (WithCost u)) : Code s (WithCost u) :=
  .thenDo a (total (.thenDo .left b) .right)

def together (a : Code s (WithCost t)) (b : Code s (WithCost u)) :
    Code s (WithCost (.both t u)) :=
  .thenDo (.pair a b)
    (.pair (.pair (.thenDo .left .left) (.thenDo .right .left))
      (.plus (.thenDo .left .right) (.thenDo .right .right)))

def useEither (r : Code s (WithCost (.choice t u)))
    (a : Code (.both s t) (WithCost v)) (b : Code (.both s u) (WithCost v)) :
    Code s (WithCost v) :=
  .thenDo (.pair .use r) (total
    (.branch (.thenDo .right .left)
      (.thenDo (.pair (.thenDo .left .left) .right) a)
      (.thenDo (.pair (.thenDo .left .left) .right) b))
    (.thenDo .right .right))

def call (r : Code s (WithCost (.give t (WithCost u)))) (x : Code s (WithCost t)) :
    Code s (WithCost u) :=
  .thenDo (together r x) (total (.fill (.thenDo .left .left) (.thenDo .left .right)) .right)

def loopBody (s t : Kind) (f : Code (.both s (.both .num t)) (WithCost t)) :
    Code (.both s (.both .num (WithCost t))) (WithCost t) :=
  total (.thenDo (.pair .left (.pair (.thenDo .right .left)
    (.thenDo .right (.thenDo .right .left)))) f) (.thenDo .right (.thenDo .right .right))

def loop (n : Code s (WithCost .num)) (z : Code s (WithCost t))
    (f : Code (.both s (.both .num t)) (WithCost t)) : Code s (WithCost t) :=
  total (.repeatOn (.thenDo n .left) z (loopBody s t f)) (.thenDo n .right)

def trace : {s t : Kind} → Code s t → Code (watched s) (Out t)
  | _,_,.use => bare .use
  | _,_,.skip => bare .skip
  | _,_,.thenDo p q => dependent (trace p) (trace q)
  | _,_,.pair p q => together (trace p) (trace q)
  | _,_,.left => bare .left
  | _,_,.right => bare .right
  | _,_,.first p => .thenDo (trace p) (.pair (.first .left) .right)
  | _,_,.second p => .thenDo (trace p) (.pair (.second .left) .right)
  | _,_,.branch r a b => useEither (trace r) (trace a) (trace b)
  | _,_,.keep p => bare (.keep (trace p))
  | _,_,.fill p q => call (trace p) (trace q)
  | _,_,.base => bare .base
  | _,_,.step p => .thenDo (trace p) (.pair (.step .left) .right)
  | _,_,.repeatOn n z f => loop (trace n) (trace z) (trace f)

theorem together_at (a : Code s (WithCost t)) (b : Code s (WithCost u)) (x : Value s) :
    eval (together a b) x =
      (((eval a x).1,(eval b x).1),plus (eval a x).2 (eval b x).2) :=
  congrArg (Prod.mk ((eval a x).1,(eval b x).1))
    (Code.sum (s := .both (WithCost t) (WithCost u))
      (.thenDo .left .right) (.thenDo .right .right) (eval a x,eval b x))

theorem dependent_at (a : Code s (WithCost t)) (b : Code t (WithCost u)) (x : Value s) :
    eval (dependent a b) x = ((eval b (eval a x).1).1,
      plus (eval b (eval a x).1).2 (eval a x).2) :=
  total_at (s := WithCost t) (.thenDo .left b) .right (eval a x)

theorem call_at (p : Code s (WithCost (.give t (WithCost u)))) (q : Code s (WithCost t))
    (x : Value s) :
    eval (call p q) x = (((eval p x).1 (eval q x).1).1,
      plus ((eval p x).1 (eval q x).1).2 (plus (eval p x).2 (eval q x).2)) := by
  unfold call
  erw [eval,together_at,total_at]
  rfl

def side (r : Code s (WithCost (.choice t u)))
    (a : Code (.both s t) (WithCost v)) (b : Code (.both s u) (WithCost v)) (x : Value s) :
    Value (WithCost v) :=
  Sum.elim (fun y => eval a (x,y)) (fun y => eval b (x,y)) (eval r x).1

theorem useEither_at (r : Code s (WithCost (.choice t u)))
    (a : Code (.both s t) (WithCost v)) (b : Code (.both s u) (WithCost v)) (x : Value s) :
    eval (useEither r a b) x =
      ((side r a b x).1,plus (side r a b x).2 (eval r x).2) := by
  unfold useEither
  rw [eval,total_at]
  rfl

theorem body_at (f : Code (.both s (.both .num t)) (WithCost t))
    (x : Value s) (i : Count) (r : Value (WithCost t)) :
    eval (loopBody s t f) (x,i,r) =
      ((eval f (x,i,r.1)).1,plus (eval f (x,i,r.1)).2 r.2) := by
  unfold loopBody
  erw [total_at]
  rfl

end ReasonProblem.Observe
