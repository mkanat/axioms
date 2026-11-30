import ObserverAxioms

/-! Boolean questions about differences between held creations. -/

namespace RelationalTime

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

/-- Interpret the question about two held differences using the order in space §2.1.
The tree records which question the observer asked. -/
def DifferenceTest.answer (C : ObserverAxioms.Comparison P) :
    DifferenceTest × (P × P) × (P × P) → Bool
  | (.less, p, q) => @decide (C.lt p q) (C.decidableLt p q)
  | (.equal, p, q) => @decide (C.Congruent p q) (C.decidableCongruent p q)

/-- Ask directly whether the two differences are equal. For a circle and a
held candidate, compare the center–candidate difference with the radius. -/
def checkCongruence (p q : P × P) : InspectionTree (DifferenceTest × (P × P) × (P × P)) :=
  .inspect (.equal, p, q) .verdict

/-- Either verdict costs one equality inspection of the two differences. -/
theorem checkCongruence_spec (C : ObserverAxioms.Comparison P) (p q : P × P) :
    let result := (checkCongruence p q).run (DifferenceTest.answer C)
    (result.1 = true ↔ C.Congruent p q) ∧
      result.2 = [(.equal, p, q)] := by
  simp [checkCongruence, InspectionTree.run, DifferenceTest.answer]

end RelationalTime
