import RelationalCrypto.Observer.PlaneRuler
import RelationalCrypto.Observer.InspectionWork

/-! Preserve each oracle's reported inspection work during the ruler search.
A width test is a strict comparison of the two segments in the local drawing. -/
open RelationalSpace RelationalTime
namespace RelationalCrypto.Bisection
open Ruler Intersections QuadraticTower

structure Reply where
  left : Bool
  work : List DifferenceTest

abbrev Reader (M : Type) := (g : Grid M) → g.Point → Reply
def Reader.verdict (read : Reader M) : Query M := fun g p => (read g p).left

inductive Event where
  | call (questions : List DifferenceTest)
  | width

def recordedSeek (read : Reader M) (b : Bracket M) : Option (Bracket M × List Event) := do
  let left := read b.grid b.lo
  if left.left then
    let (out,log) ← recordedSeek read b.growLeft
    return (out, .call left.work :: log)
  else
    let right := read b.grid b.hi
    if right.left then return (b,[.call left.work,.call right.work])
    let (out,log) ← recordedSeek read b.growRight
    return (out, .call left.work :: .call right.work :: log)
partial_fixpoint

def recordedBisect (read : Reader M) (small : Bracket M → Bool) (b : Bracket M) :
    Option (Bracket M × List Event) := do
  if small b then return (b,[.width])
  let mid := b.grid.midpoint b.lo b.hi
  let answer := read mid.grid mid.point
  let next := b.chooseHalf mid answer.left
  let (out,log) ← recordedBisect read small next
  return (out, .width :: .call answer.work :: log)
partial_fixpoint

/-- Each reply is presented on its directed output line. Read the supplied
construction records to determine its side; retain the inspections of the call. -/
def planeReader (A : Arithmetic C) (s : Catalog M (Pair C)) (o u : s.Point)
    (oracle : (stage : Catalog M (Pair C)) → stage.Point → PlaneReading M × List DifferenceTest) : Reader N :=
  fun g p =>
    let placed := placeRuler A s o u g
    let (reading,work) := oracle placed.stage (placed.ruler p)
    ⟨reading.left,work⟩

end RelationalCrypto.Bisection
