import RelationalSpace.Constructible.IntersectionSteps

open RelationalSpace

namespace RelationalCrypto.ChordSwing
open Intersections QuadraticTower

/-- Orientation read from the construction records in the public equilateral frame. -/
def leftOf {C M : Type} (A : Arithmetic C) (s : Catalog M (Pair C)) (o y w : s.Point) :=
  A.pos (wedge A (delta A (s.address y) (s.address o)) (delta A (s.address w) (s.address o)))

/-- The ordered public radii from o through base and forward specify the
positive sense. Run the two-circle intersection and retain the requested side. -/
def select {C M : Type} (A : Arithmetic C) (s : Catalog M (Pair C))
    (o base forward y : s.Point) (positive : Bool) (out : Result A s) :=
  let keepLeft := leftOf A s o base forward == positive
  let next := adjoin A out.radicand
  out.placed.points.find? fun w =>
    leftOf next out.placed.stage (out.placed.old o) (out.placed.old y) w == keepLeft

def swing {C M : Type} (A : Arithmetic C) (s : Catalog M (Pair C))
    (o base forward y p q : s.Point) (positive : Bool) : Option (Σ out : Result A s, out.placed.stage.Point) := do
  let out ← construct A s (.circle o o base) (.circle y p q)
  let w ← select A s o base forward y positive out
  return ⟨out,w⟩

end RelationalCrypto.ChordSwing
