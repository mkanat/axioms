import RelationalSpace.Finite.SegmentCopies

/-! Equimultiples, ratios, and parallel lines in the created frame. -/
namespace RelationalSpace.Intersections
open QuadraticTower
variable {C M : Type} (A : Arithmetic C)

def equalRatio (s : Catalog M (Pair C)) (a b c d : s.Point × s.Point) : Bool :=
  !nonzero A (sub A (A.mul (pairSeparation A s a) (pairSeparation A s d))
    (A.mul (pairSeparation A s c) (pairSeparation A s b)))

def homothety (s : Catalog M (Pair C)) (o u v x : s.Point) :=
  let start := s.address o
  let ratio := scaleFactor A start (s.address u) (s.address v)
  s.insert (same A) (atParameter A start (delta A (s.address x) start) ratio)

end RelationalSpace.Intersections
