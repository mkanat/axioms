import RelationalCrypto.Observer.Inspection

/-! The final instruction of the signed swing takes three already held creations.
Its only question compares the two differences from the quarter-turn marker. -/

namespace RelationalCrypto.ChordSwing

open EvaluationCost

/-- A true verdict chooses the first candidate. The public sign changes the
interpretation of the answer, so the same question serves both signs. -/
def selectionTree (first second marker : P) (forward : Bool) :
    InspectionTree (DifferenceTest × (P × P) × (P × P)) :=
  .inspect (.less, (first, marker), (second, marker))
    fun answer => .verdict (answer == forward)

def selectByMarker {P : Type*} (C : ObserverAxioms.Comparison P)
    (first second marker : P) (forward : Bool) : P :=
  let chooseFirst := (selectionTree first second marker forward).evaluate (DifferenceTest.answer C)
  if chooseFirst then first else second

/-- Take the first two distinct creations from an unordered intersection output. -/
def distinctPair [DecidableEq P] : List P → Option (P × P)
  | [] => none
  | a :: rest => (rest.find? (fun b => decide (b ≠ a))).map (fun b => (a, b))

def chooseHit [DecidableEq P] (C : ObserverAxioms.Comparison P) (hits : List P)
    (marker : P) (forward : Bool) : Option P := do
  let (first, second) ← distinctPair hits
  return selectByMarker C first second marker forward

end RelationalCrypto.ChordSwing
