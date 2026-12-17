import ReasonProblem.Diagrams.ReadingQuestion

/-! Any interpretation satisfying the tested fragment has its own set of signs
and an internal subset closed under the full proof book but omitting the
diagonal mark. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Target

namespace Carrier
variable {U : Universe} [Fragment U] {K : Carrier U}

theorem noAll (K : Carrier U) (em : Space.ClassicalCases) : ¬K.InAll Raw.calculus := by
  intro h
  let b := Raw.calculus
  have g := h K.checked K.checkedBound (K.inspectionClosed em)
  have j := K.lit (text (question b))
  exact outputDenies (b := b) ((checkGoal j j).mp g) h

theorem omission (K : Carrier U) (em : Space.ClassicalCases) :
    ∃ z, z ∈ᵛ power K.signs ∧ Reflection.Closed K.alphabet Raw.calculus (K.member z) ∧
      ¬K.member z (K.alphabet.read (atSelf Raw.calculus)) := by
  apply (em _).resolve_right
  intro h
  apply K.noAll em
  intro z t c
  exact (em _).resolve_right (fun m => h ⟨z,t,c,m⟩)

end Carrier

theorem internalOmission (em : Space.ClassicalCases) {U : Universe} [Fragment U] :
    ∃ (K : Carrier U) (z : Obj U), z ∈ᵛ power K.signs ∧
      Closed K.alphabet Raw.calculus (K.member z) ∧
      ¬K.member z (K.alphabet.read (atSelf Raw.calculus)) := by
  obtain ⟨K⟩ := carrier (U := U)
  exact ⟨K,K.omission em⟩


end Target

end ReasonProblem.Diagrams.Reflection
