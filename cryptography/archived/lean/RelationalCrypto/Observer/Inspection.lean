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

/-- Interpret the question about two held differences using the order in space §2.1.
The tree records which question the observer asked. -/
def DifferenceTest.answer (C : ObserverAxioms.Comparison P) :
    DifferenceTest × (P × P) × (P × P) → Bool
  | (.less, p, q) => @decide (C.lt p q) (C.decidableLt p q)
  | (.equal, p, q) => @decide (C.Congruent p q) (C.decidableCongruent p q)

end RelationalTime
