import RelationalCrypto.Observer.PlaneGeometry

/-! Equimultiples, ratios, and parallel lines in the created frame. -/
namespace RelationalCrypto.Intersections
open QuadraticTower
variable {C M : Type} (A : Arithmetic C)

def copyAddresses (d start : Pair C) : List M → List (Pair C)
  | [] => []
  | _ :: rest =>
    let next := atParameter A start d A.one
    next :: copyAddresses d next rest

/-- One requested endpoint for each mark, starting at the first creation
and using its directed displacement to the second as the common step. -/
def copiesAlong (s : Catalog M (Pair C)) (a b : s.Point) (ms : List M) :=
  s.insertAll (same A) (copyAddresses A (delta A (s.address b) (s.address a)) (s.address a) ms)

def equalRatio (s : Catalog M (Pair C)) (a b c d : s.Point × s.Point) : Bool :=
  !nonzero A (sub A (A.mul (pairSeparation A s a) (pairSeparation A s d))
    (A.mul (pairSeparation A s c) (pairSeparation A s b)))

def parallel (p q u v : Pair C) : Bool :=
  !nonzero A (wedge A (delta A q p) (delta A v u))

/-- The reference pair determines a scale along its ray. A nonzero component
of the first displacement suffices, even on a vertical reference line. -/
def scaleFactor (o u v : Pair C) : C :=
  let d := delta A u o
  let e := delta A v o
  if nonzero A d.1 then A.mul e.1 (A.inv d.1) else A.mul e.2 (A.inv d.2)

def homothety (s : Catalog M (Pair C)) (o u v x : s.Point) :=
  let start := s.address o
  let ratio := scaleFactor A start (s.address u) (s.address v)
  s.insert (same A) (atParameter A start (delta A (s.address x) start) ratio)

end RelationalCrypto.Intersections
