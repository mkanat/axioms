import RelationalTime.Observer.Inspection

/-! The two turns (§3.1) and one illustrative cycle per executed inspection (§4.1). -/

namespace RelationalTime.Clock

inductive Phase where
  | nearLeft | nearRight
  deriving DecidableEq

inductive Motion : Phase → Phase → Type where
  | outward : Motion .nearLeft .nearRight
  | returning : Motion .nearRight .nearLeft

/-- Represent a return by a ruler extension. The direction is given by the move. -/
def advance : Motion a b → List Unit → List Unit
  | .outward, marks => marks
  | .returning, marks => () :: marks

def cycle (marks : List Unit) := advance .returning (advance .outward marks)

end RelationalTime.Clock

namespace RelationalTime

/-- Illustrate each executed question by one oscillator cycle on the witness ruler. -/
def InspectionTree.runWithClock (read : Q → Bool) (marks : List Unit) :
    InspectionTree Q → (Bool × List Q) × List Unit
  | .verdict v => ((v, []), marks)
  | .inspect q next =>
    let answer := read q
    let (result, terminal) := (next answer).runWithClock read (Clock.cycle marks)
    ((result.1, q :: result.2), terminal)

/-- The illustrative ruler has one extra endpoint for each question on the actual branch. -/
theorem InspectionTree.runWithClock_spec (tree : InspectionTree Q) (read : Q → Bool) (marks : List Unit) :
    tree.runWithClock read marks = (tree.run read, (tree.run read).2.reverse.map (fun _ => ()) ++ marks) := by
  induction tree generalizing marks with
  | verdict => rfl
  | inspect q next ih =>
    simp [runWithClock, run, ih, Clock.cycle, Clock.advance, List.map_append, List.append_assoc]

end RelationalTime
