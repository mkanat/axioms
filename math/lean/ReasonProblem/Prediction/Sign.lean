import ReasonProblem.Prediction.Read

/-! The sign test uses two pairs of nonnegative counts with
a common positive scale. Expand the squares before comparing.
The instructions never form a negative count or request a root. -/
namespace ReasonProblem.Prediction
open Current Arithmetic Quantity CollectionOrderSyntax Selection Script Written Instructions
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

open ReasonSpace Rewriting

theorem common (w : Word) : (info w).c.den = (info w).b.den := by
  suffices h : (portion (none : Label) w).tail = (portion (some true) w).tail from
    congrArg next h
  induction w with
  | point => rfl
  | joint x y a b =>
    change Ratio.productTail Formation.halfUnit.tail
        (Ratio.productTail (portion none x).tail (portion none y).tail) =
      Ratio.productTail Formation.halfUnit.tail
        (Ratio.productTail (portion (some true) x).tail (portion (some true) y).tail)
    rw [a,b]

abbrev Vector := Count × Count

def scaled (p x y : Row) : Vector :=
  (p.b.num *ₙ (x.b.den *ₙ y.b.den),p.c.num *ₙ (x.b.den *ₙ y.b.den))

def sum (u v : Vector) : Vector := (u.1 +ₙ v.1,u.2 +ₙ v.2)
def square (a : Count) := a *ₙ a
def lhs (u v : Vector) := square v.2 +ₙ square u.2 +ₙ twice (twice (u.1 *ₙ v.1))
def rhs (u v : Vector) := twice (square u.1 +ₙ square v.1 +ₙ u.2 *ₙ v.2)

/-- Test (u₁ - v₁) + (v₂ - u₂)r ≤ 0 at the parameter of the prediction. -/
def test (u v : Vector) :=
  if below u.2 v.2 then below u.1 v.1 && below (lhs u v) (rhs u v)
  else below u.1 v.1 || below (rhs u v) (lhs u v)

def compare (p x y : Vector) :=
  (test (sum x y) (sum p p) && test y x) ||
  (test (sum p p) (sum x y) && test x y)

def forecast (p x y : Row) := compare (scaled p x y) (scaled x p y) (scaled y p x)

namespace Write
variable {s : Kind} {p x y : Value s → Row} {u v : Value s → Vector} {n : Value s → Count}

def scaleBy (a : GivesRow s p) (b : GivesRow s x) (c : GivesRow s y) :
    Gives s Duo (fun i => scaled (p i) (x i) (y i)) :=
  let d := multiply (Measure.den (middle b)) (Measure.den (middle c))
  (multiply (Measure.num (middle a)) d).withOther (multiply (Measure.num (right a)) d)

def plusPair (a : Gives s Duo u) (b : Gives s Duo v) :
    Gives s Duo (fun i => sum (u i) (v i)) :=
  (add ((previous _ _).after a) ((previous _ _).after b)).withOther
    (add ((last _ _).after a) ((last _ _).after b))

def sq (a : Makes s n) : Makes s (fun i => square (n i)) := multiply a a

def sign (a : Gives s Duo u) (b : Gives s Duo v) : Asks s (fun i => test (u i) (v i)) :=
  let i := (previous _ _).after a
  let j := (previous _ _).after b
  let k := (last _ _).after b
  let l := (last _ _).after a
  let f := add (add (sq k) (sq l)) (double (double (multiply i j)))
  let g := double (add (add (sq i) (sq j)) (multiply l k))
  let m := le i j
  (conditional (le l k) (and m (le f g)) (or m (le g f))).also (fun z => by
    dsimp only [test,lhs,rhs]
    cases below (u z).2 (v z).2 <;> rfl)

abbrev ThreeOf (t : Kind) := Kind.both t (.both t t)

def decideSign : Asks (ThreeOf Duo) (fun i => Prediction.compare i.1 i.2.1 i.2.2) :=
  let p := previous Duo (.both Duo Duo)
  let x := (previous Duo Duo).after (last Duo _)
  let y := (last Duo Duo).after (last Duo _)
  let a := plusPair p p
  let b := plusPair x y
  or (and (sign b a) (sign y x)) (and (sign a b) (sign x y))

def predict (a : GivesRow s p) (b : GivesRow s x) (c : GivesRow s y) :
    Asks s (fun i => forecast (p i) (x i) (y i)) :=
  decideSign.after <| (scaleBy a b c).withOther <|
    (scaleBy b a c).withOther (scaleBy c a b)

end Write
end ReasonProblem.Prediction
