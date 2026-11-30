import RelationalSpace.Constructible.IncidenceTests

/-! Finite chains of congruent segments in the created frame. -/
namespace RelationalSpace.Intersections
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

end RelationalSpace.Intersections
