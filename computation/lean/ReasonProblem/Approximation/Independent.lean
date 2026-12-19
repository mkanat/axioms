import ReasonProblem.Approximation.Validity

/-! One fixed arithmetic formula expresses the absence of a failed
pair of requests. The omitted program is a genuine name of zero. -/
namespace ReasonProblem.Measure.Certification
open Current Arithmetic Quantity Script Selection Instructions Arity Thirds Simulate
  CollectionRatioSyntax
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Gap
open Describe Written ClassicalProof

def bad (p : Raw) := (query failures).sentence (Simulate.write p)
def valid (p : Raw) := Claim.deny (bad p)

theorem meaning_valid (p : Raw) :
    Claim.trueAt noRoles absent (valid p) ↔ Valid (decode p) :=
  (not_congr ((query failures).actual (Simulate.write p))).trans (no_failure p).symm

def proofTest := Numbering.denials (query failures).text

theorem proof_iff (p : Raw) :
    proofTest.Appears (Simulate.write p) ↔ Nonempty (PA (valid p)) :=
  Numbering.exactly (query failures).text (Simulate.write p)

theorem safe : Sound proofTest := by
  intro p g
  obtain ⟨d⟩ := (proof_iff p).mp g
  exact (no_failure p).mpr ((query failures).denied (i := Simulate.write p) d)

def exampleProgram := omitted proofTest

theorem correct : Valid (decode exampleProgram) := (misses proofTest safe).1

def exampleName : Name := ⟨decode exampleProgram,raw exampleProgram,correct⟩

theorem exact_zero (x : Count) :
    exampleName.output x = ⟨Ratio.none,Ratio.none⟩ := by
  rw [Name.delivered]
  let i := Question.index (candidate proofTest)
  have e := (good Question.search i).mp correct
  exact (answers Question.search i x).trans
    (congrArg point (Question.search.never e x))

theorem all_checks (i j : Count) : accept exampleProgram i j :=
  (checks exampleProgram).mp correct i j

theorem unprovable : ¬Nonempty (PA (valid exampleProgram)) :=
  fun h => (misses proofTest safe).2 ((proof_iff exampleProgram).mpr h)

theorem no_counterproof : ¬Nonempty (PA (Claim.deny (valid exampleProgram))) := by
  rintro ⟨h⟩
  have g : PA (bad exampleProgram) := .apply (.remove _) h
  exact (query failures).affirmed (i := Simulate.write exampleProgram) g
    ((no_failure exampleProgram).mp correct)

theorem independent : Claim.trueAt noRoles absent (valid exampleProgram) ∧
    ¬Nonempty (PA (valid exampleProgram)) ∧ ¬Nonempty (PA (Claim.deny (valid exampleProgram))) :=
  ⟨(meaning_valid _).mpr correct,unprovable,no_counterproof⟩

theorem no_direct : ¬Nonempty (TheoremOf (valid exampleProgram)) ∧
    ¬Nonempty (TheoremOf (Claim.deny (valid exampleProgram))) :=
  ⟨fun ⟨d⟩ => unprovable ⟨PA.ofBook d⟩,fun ⟨d⟩ => no_counterproof ⟨PA.ofBook d⟩⟩

end Gap
end ReasonProblem.Measure.Certification
