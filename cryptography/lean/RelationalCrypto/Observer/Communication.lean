import RelationalSpace.Constructible.IntersectionSteps

/-! Reproduce a position from three identified frame points and three
segments already available to the recipient. All arithmetic works on records. -/

open RelationalSpace

namespace RelationalCrypto.Communication
open Intersections QuadraticTower
variable {C M : Type} (A : Arithmetic C)

/-- A segment in the public presentation specifies the separation from a frame point. -/
structure Reference (P : Type) where
  center : P
  segment : P × P

/-- Subtracting two circle equations gives a linear equation in the displacement
from the first center. These are its coefficients in the equilateral basis. -/
def row (d : Pair C) : Pair C :=
  (A.add (A.add d.1 d.1) d.2, A.add d.1 (A.add d.2 d.2))

def locate (o b c : Pair C) (r s t : C) : Option (Pair C) := do
  let d := delta A b o
  let e := delta A c o
  let u := row A d
  let v := row A e
  let det := wedge A u v
  guard (nonzero A det)
  let right := (A.add (square A d) (sub A r s), A.add (square A e) (sub A r t))
  let inv := A.inv det
  let x := (A.add o.1 (A.mul (wedge A right (u.2,v.2)) inv),
            A.add o.2 (A.mul (wedge A (u.1,v.1) right) inv))
  let fits := fun center radius => !nonzero A (sub A (separation A x center) radius)
  guard (fits o r && fits b s && fits c t)
  return x

/-- Insert the reconstructed point, reusing its creation when already present. -/
def reproduce (stage : Catalog M (Pair C)) (a b c : Reference stage.Point) : Option stage.Placement := do
  let x ← locate A (stage.address a.center) (stage.address b.center) (stage.address c.center)
    (pairSeparation A stage a.segment) (pairSeparation A stage b.segment) (pairSeparation A stage c.segment)
  return stage.insert (same A) x

end RelationalCrypto.Communication
