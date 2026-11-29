import RelationalCrypto.Observer.Clock
import RelationalCrypto.Models.Ruler
import RelationalCrypto.Mask

/-! Inspection counts (§5.1) and the high-level geometric schedule (§6.3). -/

namespace RelationalCrypto.EvaluationCost

inductive DifferenceTest where
  | less | equal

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

end RelationalCrypto.EvaluationCost
