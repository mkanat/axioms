import RelationalCrypto.Observer.AffineFrame

/-! The adaptive probe of §5.3. Every issued call is a separate node. The
returned Boolean tests the geometric identity on a completed transcript. -/
open RelationalSpace

namespace RelationalCrypto.ThreeRoundProbe

open Intersections QuadraticTower AffineCollapse

/-- The input radius and a perpendicular of fixed relative length supply a
frame. Reusing the two mark coefficients in the new frame transfers the turn. -/
def radialFrame {C : Type} (A : Arithmetic C) (o a : Pair C) : Triple (Pair C) :=
  let d := delta A a o
  let ortho := (A.neg (A.add d.1 (A.add d.2 d.2)), A.add (A.add d.1 d.1) d.2)
  ⟨o,a,atParameter A o ortho A.one⟩

def placeTransfer {C M : Type} (A : Arithmetic C) (s : Catalog M (Pair C)) (o a b x : s.Point) :=
  let basis := radialFrame A (s.address o) (s.address a)
  let target := radialFrame A (s.address o) (s.address x)
  s.insert (same A) (placeCoefficients A target (coefficients A basis (s.address b)))

inductive Query (P : Type) where
  | done (holds : Bool)
  | forward (input : P) (next : P → Query P)
  | inverse (input : P) (next : P → Query P)

def procedure (same : X → X → Bool) (moveX : X → X → X → X) (moveY : Y → Y → Y → Y)
    (x : X) (y a b : Y) : Query (X × Y) :=
  .forward (x,y) fun first =>
    let check (z : Y) (second : X × Y) :=
      Query.inverse (second.1,moveY z y second.2) fun third =>
        .done (same third.1 (moveX first.1 second.1 x))
    .forward (x,a) fun candidate =>
      if same first.1 candidate.1 then
        .forward (x,b) fun last =>
          if same first.1 last.1 then .done false else check b last
      else check a candidate

end RelationalCrypto.ThreeRoundProbe
