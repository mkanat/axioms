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

def InspectionTree.run (read : Q → Bool) : InspectionTree Q → Bool × List Q
  | .verdict v => (v, [])
  | .inspect q next =>
    let (v, rest) := (next (read q)).run read
    (v, q :: rest)

/-- Execute the same questions with the return move coupled to witness creation.
The initial state of each inspection is the end of the previous full cycle. -/
def InspectionTree.runWithClock (read : Q → Bool) (marks : List Unit) :
    InspectionTree Q → (Bool × List Q) × List Unit
  | .verdict v => ((v, []), marks)
  | .inspect q next =>
    let answer := read q
    let (result, terminal) := (next answer).runWithClock read (Clock.cycle marks)
    ((result.1, q :: result.2), terminal)

/-- Coupling preserves every answer and the ordered list of questions, including
for adaptive branches. Only the questions actually asked contribute endpoints. -/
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
