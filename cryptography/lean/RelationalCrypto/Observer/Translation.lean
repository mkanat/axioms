import RelationalSpace.Constructible.IntersectionSteps

open RelationalSpace

namespace RelationalCrypto.Translation
open Intersections QuadraticTower

/-- Apply the directed displacement from the held origin to the held key.
Exchanging origin and key runs the inverse procedure. -/
def place (A : Arithmetic C) (s : Catalog M (Pair C)) (origin key message : s.Point) :=
  s.insert (same A) (atParameter A (s.address message) (delta A (s.address key) (s.address origin)) A.one)

end RelationalCrypto.Translation
