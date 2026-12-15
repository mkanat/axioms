import RelationalCrypto.Observer.Inspection

/-! The actual Axiom 4 questions asked by a finite execution (§4.1). -/

namespace RelationalTime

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
