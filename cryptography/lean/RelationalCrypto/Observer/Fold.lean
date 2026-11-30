import RelationalSpace.Constructible.IntersectionSteps

open RelationalSpace

namespace RelationalCrypto.Fold
open Intersections QuadraticTower
variable {C M : Type} (A : Arithmetic C)

/-- Reflect in the bisector of two held points by moving in the base direction. -/
def reflected (a b x : Pair C) :=
  let offset := sub A (separation A x b) (separation A x a)
  atParameter A x (delta A b a) (A.mul offset (A.inv (separation A a b)))

/-- An Axiom 4 comparison selects the side. Points on the crease are kept. -/
def place (s : Catalog M (Pair C)) (a b x : s.Point) : Catalog.Placement s :=
  if less A s (x,b) (x,a) then s.insert (same A) (reflected A (s.address a) (s.address b) (s.address x))
  else ⟨s,id,x⟩

end RelationalCrypto.Fold
