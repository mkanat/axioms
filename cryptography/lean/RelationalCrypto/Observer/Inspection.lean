import ObserverAxioms
import RelationalCrypto.Observer.Clock

/-! Boolean questions about differences between held creations. -/

namespace RelationalCrypto.EvaluationCost

inductive DifferenceTest where
  | less | equal

/-- A finite procedure whose only input-dependent observations are Boolean
inspections. The next question can depend on all the answers so far. -/
inductive InspectionTree (Q : Type*) where
  | verdict (value : Bool)
  | inspect (question : Q) (next : Bool → InspectionTree Q)

/-- The observer follows the answers to a verdict. This takes no clock or log. -/
def InspectionTree.evaluate (read : Q → Bool) : InspectionTree Q → Bool
  | .verdict v => v
  | .inspect q next => (next (read q)).evaluate read

/-- The proof also describes which questions occurred along that execution. -/
def InspectionTree.run (read : Q → Bool) : InspectionTree Q → Bool × List Q
  | .verdict v => (v, [])
  | .inspect q next =>
    let (v, rest) := (next (read q)).run read
    (v, q :: rest)

theorem InspectionTree.run_verdict (tree : InspectionTree Q) (read : Q → Bool) :
    (tree.run read).1 = tree.evaluate read := by
  induction tree with
  | verdict => rfl
  | inspect q next ih => exact ih (read q)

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

/-- Interpret the question about two held differences using the order in §2.1.
The tree records which question the observer asked. -/
def DifferenceTest.answer (C : ObserverAxioms.Comparison P) :
    DifferenceTest × (P × P) × (P × P) → Bool
  | (.less, p, q) => @decide (C.lt p q) (C.decidableLt p q)
  | (.equal, p, q) => @decide (C.Congruent p q) (C.decidableCongruent p q)

/-- Ask directly whether the two differences are equal. For a circle and a
held candidate, compare the center–candidate difference with the radius. -/
def checkCongruence (p q : P × P) : InspectionTree (DifferenceTest × (P × P) × (P × P)) :=
  .inspect (.equal, p, q) .verdict

end RelationalCrypto.EvaluationCost
