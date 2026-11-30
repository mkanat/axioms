import RelationalCrypto.Observer.Communication

open RelationalSpace

namespace RelationalCrypto.Similarity
open Intersections QuadraticTower
variable {C M : Type} (A : Arithmetic C)

/-- The two equilateral intersections on a directed base in the ordered frame. -/
def tip (a b : Pair C) (positive : Bool) : Pair C :=
  let d := delta A b a
  if positive then (sub A a.1 d.2, A.add a.2 (A.add d.1 d.2))
  else (A.add a.1 (A.add d.1 d.2), sub A a.2 d.1)

/-- Recover a preimage by the three transferred radii. The orientation is
part of the supplied information about the transformation. -/
def recover (s : Catalog M (Pair C)) (a b c d target : s.Point) (positive : Bool) := do
  let p := s.address a
  let q := s.address b
  let r := s.address c
  let t := s.address d
  let scale := A.mul (separation A p q) (A.inv (separation A r t))
  let radius := fun center => A.mul (separation A (s.address target) center) scale
  let answer ← Communication.locate A p q (tip A p q true) (radius r) (radius t) (radius (tip A r t positive))
  return s.insert (same A) answer

end RelationalCrypto.Similarity
