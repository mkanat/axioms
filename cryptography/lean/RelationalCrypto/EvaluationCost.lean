import RelationalCrypto.Observer.SwingSelection
import RelationalCrypto.Models.Ruler
import RelationalCrypto.Mask

/-! Inspection counts (§5.1) and the high-level geometric schedule (§6.3). -/

namespace RelationalCrypto.EvaluationCost

/-- On a common witness ruler, Definition 2 compares the inspection counts of
two runs when the markers record just their inspections. -/
theorem inspection_duration (steps : List M) (p q : Ruler.Point steps)
    (first second : List DifferenceTest)
    (hp : Ruler.index steps p = first.length)
    (hq : Ruler.index steps q = second.length) :
    (Ruler.comparison steps).Between (Ruler.origin steps) p q ∧ p ≠ q ↔
      first.length < second.length := by
  rw [← hp, ← hq]
  exact Ruler.duration_iff steps p q

/-- Any two finite inspection runs admit a common ruler for Definition 2.
Its endpoints witness their costs even when neither observer keeps a record. -/
theorem finite_run_ruler (first : InspectionTree Q) (readFirst : Q → Bool)
    (second : InspectionTree R) (readSecond : R → Bool) :
    ∃ (steps : List Unit) (p q : Ruler.Point steps),
      Ruler.index steps p = (first.run readFirst).2.length ∧
      Ruler.index steps q = (second.run readSecond).2.length ∧
      ((Ruler.comparison steps).Between (Ruler.origin steps) p q ∧ p ≠ q ↔
        (first.run readFirst).2.length < (second.run readSecond).2.length) := by
  let a := (first.run readFirst).2
  let b := (second.run readSecond).2
  let steps := a.map (fun _ => ()) ++ b.map (fun _ => ())
  obtain ⟨p, hp, _⟩ := Ruler.terminal_marker steps a (by simp [steps])
  obtain ⟨q, hq, _⟩ := Ruler.terminal_marker steps b (by simp [steps])
  exact ⟨steps, p, q, hp, hq, by
    change _ ↔ a.length < b.length
    rw [← hp, ← hq]
    exact Ruler.duration_iff steps p q⟩

/-- Either verdict costs one equality inspection of the two differences. -/
theorem checkCongruence_spec (C : ObserverAxioms.Comparison P) (p q : P × P) :
    let result := (checkCongruence p q).run (DifferenceTest.answer C)
    (result.1 = true ↔ C.Congruent p q) ∧
      result.2 = [(.equal, p, q)] := by
  simp [checkCongruence, InspectionTree.run, DifferenceTest.answer]

section FormZero

open Mask
variable {P Q : Type*} [DecidableEq P] {a b : P}

/-- A decision tree with no input-dependent information before its first question
cannot decide both cases without asking. This is conditional on that interface. -/
theorem reused_equality_needs_inspection (distinct : a ≠ b) (tree : InspectionTree Q)
    (read : Message a b → Message a b → Q → Bool)
    (correct : ∀ (t : Law) (m n : Message a b),
      (tree.run (read (encrypt t m) (encrypt t n))).1 = decide (m = n))
    (c d : Message a b) : (tree.run (read c d)).2 ≠ [] := by
  cases tree with
  | verdict v =>
    have same := correct .keep (first a b) (first a b)
    have different := correct .keep (first a b) (second a b)
    have ne : first a b ≠ second a b := fun h => distinct (congrArg Subtype.val h)
    simp [InspectionTree.run] at same
    simp [InspectionTree.run, ne, same] at different
  | inspect q next => simp [InspectionTree.run]

/-- When the output identities are given, their equality verdict already answers
the plaintext question. The procedure inspects no differences. -/
theorem reused_equality_from_identity (t : Law) (m n : Message a b) (same : Bool)
    (known : same = decide (encrypt t m = encrypt t n)) (read : Q → Bool) :
    (InspectionTree.verdict same).run read = (decide (m = n), []) := by
  simp only [known, InspectionTree.run, reused_equality]

/-- A procedure can also explicitly compare the output difference to a
self-difference. This optional implementation spends one difference inspection. -/
theorem reused_equality_one_inspection (C : ObserverAxioms.Comparison (Message a b))
    (t : Law) (m n : Message a b) :
    let c := encrypt t m
    let d := encrypt t n
    let result := (checkCongruence (c, d) (c, c)).run (DifferenceTest.answer C)
    (result.1 = true ↔ m = n) ∧ result.2 = [(.equal, (c, d), (c, c))] := by
  have test := checkCongruence_spec C (encrypt t m, encrypt t n) (encrypt t m, encrypt t m)
  exact ⟨test.1.trans (C.congruent_diagonal_iff.trans (reused_equality t m n)), test.2⟩

end FormZero

/-- The geometric schedule describes the desired constructions. Its instruction
list records only the inspections explicitly written in the schedule. -/
inductive ScheduleInstruction where
  | creationIdentity
  | inspect (test : DifferenceTest)
  | line | circle | intersect

def explicitInspections (schedule : List ScheduleInstruction) : List DifferenceTest :=
  schedule.filterMap fun
    | .inspect kind => some kind
    | _ => none

open ScheduleInstruction

/-- Branches of the public signed-swing schedule, named for the checks it makes.
The middle branch finds the reference antipode among the two diameter handles. -/
inductive SwingBranch where
  | atReference | antipodeOnDiameter | reflect

/-- Record the executed instructions, including the paper's padding checks.
Both orientations use the same final comparison. -/
def swingSteps (branch : SwingBranch) : List ScheduleInstruction :=
  let checkEquality := creationIdentity
  let diameterSteps := [circle, circle, intersect, line, intersect, checkEquality, checkEquality]
  let quarterTurn := match branch with
    | .atReference => List.replicate 10 checkEquality
    | .antipodeOnDiameter => diameterSteps ++ List.replicate 3 checkEquality
    | .reflect => diameterSteps ++ [circle, intersect, checkEquality]
  [circle, intersect, checkEquality] ++ quarterTurn ++ [inspect .less]

theorem swing_instructions (branch : SwingBranch) : (swingSteps branch).length = 14 := by
  cases branch <;> decide

theorem swing_explicit_inspections (branch : SwingBranch) :
    explicitInspections (swingSteps branch) = [.less] := by
  cases branch <;> rfl

theorem round_instructions (first second : SwingBranch) :
    (swingSteps first ++ swingSteps second).length = 28 := by
  rw [List.length_append, swing_instructions, swing_instructions]

/-- The actual Axiom 4 questions executed by an implementation while preparing
one swing, followed by the question on the two candidates and their marker.
Labels can belong to different creation stages in the same round. -/
structure SwingInspectionTrace where
  preparation : List DifferenceTest
  Point : Type
  comparison : ObserverAxioms.Comparison Point
  forward : Bool
  first : Point
  second : Point
  marker : Point

def SwingInspectionTrace.tests (run : SwingInspectionTrace) : List DifferenceTest :=
  let selection := ChordSwing.selectionTree run.first run.second run.marker run.forward
  run.preparation ++ (selection.run (DifferenceTest.answer run.comparison)).2.map Prod.fst

/-- In a Form III chain each double swing executes its two selection questions.
The formula applies to each completed run even when the preparations differ. -/
theorem chain_inspections (rounds : List (SwingInspectionTrace × SwingInspectionTrace)) :
    (rounds.flatMap (fun r => r.1.tests ++ r.2.tests)).length =
      (rounds.map (fun r => r.1.preparation.length + r.2.preparation.length)).sum + 2 * rounds.length := by
  induction rounds with
  | nil => rfl
  | cons r rs ih =>
    obtain ⟨a, b⟩ := r
    rw [List.flatMap_cons, List.length_append, ih]
    simp only [List.length_append, SwingInspectionTrace.tests,
      ChordSwing.selectionTree, InspectionTree.run, List.map_cons, List.map_nil,
      List.length_cons, List.length_nil, List.sum_cons]
    omega

end RelationalCrypto.EvaluationCost
