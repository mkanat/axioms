import ReasonProblem.Diagrams.SameInstructions

/-! One finite conjunction has a checkable citation even without classical
premises. A uniform transition from a checked citation to a derivation from the
tested proof rules would give an excluded interpretation. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace SetProof.CheckedObstruction
open Check Henkin Approximation Sign

def Receipts (p : Statement) :=
  ∃ a b, premises axioms a = some p ∧ premises classical b = some p ∧
    check axioms (closed p) (fork a repeatGiven) = true ∧
    check classical (closed p) (fork b repeatGiven) = true

theorem bothReaders {p : Statement} (k : Part ZFC p) : Receipts p := by
  obtain ⟨a,e,l⟩ := acceptsPart allZFC k
  obtain ⟨b,f,r⟩ := acceptsPart allClassical (enlarge (fun t => Or.inl t) k)
  exact ⟨a,b,e,f,l,r⟩

theorem records (em : Space.ClassicalCases) {p : Statement} (h : NoReading p) :
    ¬Change.WithRecords p := by
  rintro ⟨I,J,A,B,F,a,b,u⟩
  obtain ⟨η,m⟩ := (forSomeTuple em a b (F.assertion (.and substitution p)) _ _).mp (u.sound em)
  have t := (F.assertionAt em η _).mp m
  exact h I J A B F η ((substitutionAt _).mp t.1) t.2

theorem separation (em : Space.ClassicalCases) :
    ∃ p, Part Tested p ∧ Part ZFC p ∧ Receipts p ∧ ¬FixedList p ∧ ¬CommonList p ∧
      ¬CanProve p ∧ ¬Change.WithRecords p := by
  obtain ⟨p,k,_,h⟩ := readings em
  exact ⟨p,k,k.weaken,bothReaders k.weaken,noFixedList em h,noCommonList em h,
    noJoint p em h,records em h⟩

theorem noReflection (em : Space.ClassicalCases) :
    ¬∀ p, Confirms p → CanProve p := by
  intro h
  obtain ⟨p,_,_,⟨_,_,_,_,_,k⟩,_,_,e,_⟩ := separation em
  exact e (h p ⟨_,k⟩)

end SetProof.CheckedObstruction

end ReasonProblem.Diagrams.Reflection
