import RelationalCrypto.Observer.Bisection
import RelationalCrypto.Observer.PositionRecord
import RelationalSpace.Constructible.IncidenceTests

open RelationalSpace

namespace RelationalCrypto.Bisection
open Intersections QuadraticTower Ruler

variable {M N C : Type}

/-- Insert every endpoint of a ruler into a plane catalog, retaining both
sets of labels. An endpoint already present in the frame is reused. -/
structure PlacedRuler (s : Catalog M (Pair C)) (steps : List N) where
  stage : Catalog M (Pair C)
  old : s.Point → stage.Point
  ruler : Ruler.Point steps → stage.Point

def placeEndpoints (A : Arithmetic C) (s : Catalog M (Pair C)) :
    (steps : List N) → (Ruler.Point steps → Pair C) → PlacedRuler s steps
  | [], f =>
    let out := s.insert (same A) (f ())
    ⟨out.stage, out.old, fun _ => out.point⟩
  | _ :: steps, f =>
    let earlier := placeEndpoints A s steps (fun p => f (some p))
    let out := earlier.stage.insert (same A) (f none)
    ⟨out.stage, out.old ∘ earlier.old, fun p => p.elim out.point (out.old ∘ earlier.ruler)⟩

/-- The two given plane creations specify the origin, unit, and orientation.
The signed mark records of the grid place each endpoint on their line. -/
def placeRuler (A : Arithmetic C) (s : Catalog M (Pair C)) (o u : s.Point) (g : Grid N) :=
  let line := delta A (s.address u) (s.address o)
  placeEndpoints A s g.steps fun p =>
    let record := ((RatioPlane.Stage.fromGrid g).address p).1
    atParameter A (s.address o) line (Communication.readMarks A record)

/-- Test strict tolerance by inspecting the actual two pairs of creations in
one plane catalog. The tolerance segment can have any direction. -/
def planeSmall (A : Arithmetic C) (s : Catalog M (Pair C)) (o u a b : s.Point) (br : Bracket N) :=
  let placed := placeRuler A s o u br.grid
  less A placed.stage (placed.ruler br.lo, placed.ruler br.hi) (placed.old a, placed.old b)

def furthest (A : Arithmetic C) : (steps : List M) → (Ruler.Point steps → C) → Ruler.Point steps
  | [], _ => ()
  | _ :: steps, score =>
    let best := some (furthest A steps (fun p => score (some p)))
    if A.pos (sub A (score none) (score best)) then none else best

def scoreAlong (A : Arithmetic C) (d p : Pair C) :=
  A.add (A.mul d.1 p.1) (A.mul d.2 p.2)

structure ToleranceCopy (s : Catalog M (Pair C)) where
  stage : Catalog M (Pair C)
  old : s.Point → stage.Point
  start : stage.Point
  finish : stage.Point

/-- For a chosen positive difference make two fresh tolerance endpoints. Take
two more steps of the chosen displacement past a maximal existing projection. -/
def copyTolerance (A : Arithmetic C) (s : Catalog M (Pair C)) (a b : s.Point) : ToleranceCopy s :=
  let d := delta A (s.address b) (s.address a)
  let edge := furthest A s.steps (fun p => scoreAlong A d (s.address p))
  let x := atParameter A (s.address edge) d A.one
  let y := atParameter A x d A.one
  let first := s.insert (same A) x
  let second := first.stage.insert (same A) y
  ⟨second.stage, second.old ∘ first.old, second.old first.point, second.point⟩

theorem furthest_maximal (A : Arithmetic C) (hold : C → C → Prop)
    (refl : ∀ v, hold v v) (trans : ∀ {v w z}, hold v w → hold w z → hold v z)
    (choose : ∀ v w, if A.pos (sub A v w) then hold w v else hold v w)
    (steps : List M) (score : Ruler.Point steps → C) (p : Ruler.Point steps) :
    hold (score p) (score (furthest A steps score)) := by
  induction steps with
  | nil => cases p; exact refl _
  | cons mark steps ih =>
    let best := some (furthest A steps (fun p => score (some p)))
    have order := choose (score none) (score best)
    change hold _ (score (if A.pos (sub A (score none) (score best)) then none else best))
    by_cases branch : A.pos (sub A (score none) (score best)) = true
    · simp [branch] at order ⊢
      cases p with
      | none => exact refl _
      | some p => exact trans (ih (fun q => score (some q)) p) order
    · simp [branch] at order ⊢
      cases p with
      | none => exact order
      | some p => exact ih (fun q => score (some q)) p

/-- Two known image points orient the output line. An oracle response and the
public target have been reproduced in the same local catalog as those points. -/
structure PlaneReading (M : Type) where
  Coeff : Type
  ops : Arithmetic Coeff
  catalog : Catalog M (Pair Coeff)
  first : catalog.Point
  second : catalog.Point
  image : catalog.Point
  target : catalog.Point

def PlaneReading.left (r : PlaneReading M) : Bool :=
  let addr := r.catalog.address
  let parameter := scaleFactor r.ops (addr r.first) (addr r.second)
  !r.ops.pos (sub r.ops (parameter (addr r.target)) (parameter (addr r.image)))

def PlaneReading.hit (r : PlaneReading M) := decide (r.image = r.target)

/-- Each oracle call receives an actual plane point placed on the input line. -/
def askPlane (A : Arithmetic C) (s : Catalog M (Pair C)) (o u : s.Point)
    (oracle : (stage : Catalog M (Pair C)) → stage.Point → PlaneReading M) : Query N :=
  fun g p =>
    let placed := placeRuler A s o u g
    (oracle placed.stage (placed.ruler p)).left

end RelationalCrypto.Bisection
