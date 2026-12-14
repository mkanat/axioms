import RelationalSpace.Constructible.MarkArithmetic

/-! Exact operations on pairs of earlier records, adjoining one positive square
root at each extension. The initial operations use mark records. -/

namespace RelationalSpace.QuadraticTower

structure Arithmetic (C : Type) where
  zero : C
  one : C
  add : C → C → C
  neg : C → C
  mul : C → C → C
  inv : C → C
  pos : C → Bool

variable {C : Type} (A : Arithmetic C) (r : C)

def sub (x y : C) := A.add x (A.neg y)
def nonzero (x : C) := A.pos x || A.pos (A.neg x)

def norm (p : C × C) :=
  sub A (A.mul p.1 p.1) (A.mul r (A.mul p.2 p.2))

/-- Sign of a + b√r for r > 0. For opposite signs compare a² and rb². -/
def positive (p : C × C) : Bool :=
  if A.pos (A.neg p.2) then A.pos p.1 && A.pos (norm A r p)
  else if A.pos (A.neg p.1) then A.pos (A.neg (norm A r p))
  else A.pos p.1 || A.pos p.2

/-- When the norm vanishes, either the value vanishes or its conjugate does.
In the latter case the value is 2a. This also covers a redundant radical. -/
def reciprocal (p : C × C) : C × C :=
  let n := norm A r p
  if nonzero A n then (A.mul p.1 (A.inv n), A.mul (A.neg p.2) (A.inv n))
  else if positive A r p || positive A r (A.neg p.1, A.neg p.2) then
    (A.inv (A.add p.1 p.1), A.zero)
  else (A.zero, A.zero)

def adjoin : Arithmetic (C × C) where
  zero := (A.zero, A.zero)
  one := (A.one, A.zero)
  add x y := (A.add x.1 y.1, A.add x.2 y.2)
  neg x := (A.neg x.1, A.neg x.2)
  mul x y := (A.add (A.mul x.1 y.1) (A.mul r (A.mul x.2 y.2)),
              A.add (A.mul x.1 y.2) (A.mul x.2 y.1))
  inv := reciprocal A r
  pos := positive A r

def discriminant (a b c : C) :=
  let ac := A.mul a c
  let twice := A.add ac ac
  sub A (A.mul b b) (A.add twice twice)

/-- A tangency or a miss needs no radical. Using 1 in those cases permits a
single result type and leaves old records unchanged. -/
def rootRadicand (a b c : C) :=
  let d := discriminant A a b c
  if A.pos d then d else A.one

def roots (a b c : C) : List (C × C) :=
  let d := discriminant A a b c
  let k := A.inv (A.add a a)
  let h := A.mul (A.neg b) k
  if A.pos d then [(h,k), (h,A.neg k)]
  else if A.pos (A.neg d) then []
  else [(h,A.zero)]

def marks {M : Type} (mark : M) : Arithmetic (RatioPlane.Record M) where
  zero := .blank mark
  one := .unit mark
  add x y := (x.add y).reduced
  neg := .neg
  mul x y := (x.mul y).reduced
  inv := .inv
  pos := RatioPlane.Record.isPositive

end RelationalSpace.QuadraticTower
