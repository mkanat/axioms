import RelationalCrypto.Observer.Communication
import RelationalCrypto.Observer.IntersectionPlacement

/-! A signed swing from local construction records. The forward quarter is
specified by its distances to three public creations. The program places or
reuses the marker and both circle intersections before asking which is nearer. -/
namespace RelationalCrypto.ChordSwing
open RelationalSpace Intersections QuadraticTower IntersectionPlacement

/-- A forward quarter turn fixes the center, sends the backward quarter to the
base, and sends the base to the forward quarter. Transport those three segments. -/
def quarterRecord (A : Arithmetic C) (s : Catalog M (Pair C)) (o b front back y : s.Point) :=
  Communication.locate A (s.address o) (s.address b) (s.address front)
    (pairSeparation A s (y,o)) (pairSeparation A s (y,back)) (pairSeparation A s (y,b))

def prepareSwing (A : Arithmetic C) (s : Catalog M (Pair C)) (o b front back y p q : s.Point) :
    Option (Instructions s.mark s.steps) := do
  let marker ← quarterRecord A s o b front back y
  let cs ← candidates A (.circle (s.address o) (s.address o) (s.address b))
    (.circle (s.address y) (s.address p) (s.address q))
  return compile (adjoin A cs.radicand) (s.map (lift A)) (lift A marker :: cs.points)

/-- Point identities distinguish the marker role and the two endpoints.
Ask the final strict comparison of the actual held differences. -/
def finishSwing (out : Output (M := M) initial) (C : ObserverAxioms.Comparison (Ruler.Point out.steps))
    (forward : Bool) : Option (Ruler.Point out.steps) × List (EvaluationCost.Question (Ruler.Point out.steps)) :=
  match out.points with
  | [] => (none, [])
  | marker :: hits => EvaluationCost.selectScanned C (hits, []) marker forward

/-- Seven ordered position presentations: center, base, forward quarter,
backward quarter, starting point, then the two endpoints of the opening. -/
def prepareDrawing (d : Drawing) : Option (Instructions d.catalog.mark d.catalog.steps) :=
  match d.inputs with
  | q :: p :: y :: back :: f :: b :: o :: _ => prepareSwing d.ops d.catalog o b f back y p q
  | _ => none

structure Prepared where
  drawing : Drawing
  choices : Instructions drawing.catalog.mark drawing.catalog.steps

def Prepared.place (packet : Prepared) :=
  packet.choices.run (less packet.drawing.ops packet.drawing.catalog)

/-- Start at the shared seed and obtain every local input record from §3 words. -/
def fromPresentations [DecidableEq P] (a b : P) (words : List (List P)) : Option Prepared := do
  let drawing ← Drawing.seed.load a b words
  match prepareDrawing drawing with
  | none => none
  | some choices => return ⟨drawing, choices⟩

end RelationalCrypto.ChordSwing
