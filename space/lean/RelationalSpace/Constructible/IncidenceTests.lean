import RelationalSpace.Constructible.IntersectionSteps

/-! Tests and segment transport on construction records in the equilateral frame. -/

namespace RelationalSpace.Intersections

open QuadraticTower
variable {C M : Type} (A : Arithmetic C)

def between (a b c : Pair C) : Bool :=
  let base := separation A a c
  !nonzero A (wedge A (delta A b a) (delta A c a)) &&
    !A.pos (sub A (separation A a b) base) && !A.pos (sub A (separation A c b) base)

def onRay (a c x : Pair C) : Bool := between A a x c || between A a c x

inductive TransportResult (s : Catalog M (Pair C)) where
  | existing (p : s.Point)
  | intersection (out : Result A s) (p : out.placed.stage.Point)

def Result.forward {s : Catalog M (Pair C)} (out : Result A s) (a c : s.Point)
    (p : out.placed.stage.Point) : Bool :=
  let atPoint := out.placed.stage.address
  onRay (adjoin A out.radicand) (atPoint (out.placed.old a)) (atPoint (out.placed.old c)) (atPoint p)

/-- A zero-length segment ends at the ray's origin. Otherwise retain the forward
intersection with the circle. A ray must have distinct defining points. -/
def transport (s : Catalog M (Pair C)) (a c u v : s.Point) : Option (TransportResult A s) := do
  guard (!same A (s.address a) (s.address c))
  if same A (s.address u) (s.address v) then return .existing a
  let out ← construct A s (.line a c) (.circle a u v)
  let p ← out.placed.points.find? (out.forward A a c)
  return .intersection out p

/-- The reference pair determines a scale along its ray. A nonzero component
of the first displacement suffices, even on a vertical reference line. -/
def scaleFactor (o u v : Pair C) : C :=
  let d := delta A u o
  let e := delta A v o
  if nonzero A d.1 then A.mul e.1 (A.inv d.1) else A.mul e.2 (A.inv d.2)

def parallel (p q u v : Pair C) : Bool :=
  !nonzero A (wedge A (delta A q p) (delta A v u))

end RelationalSpace.Intersections
