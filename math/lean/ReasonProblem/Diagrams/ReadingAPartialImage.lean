import ReasonProblem.Diagrams.TheInputSetAsAnExtraParameter

/-! Identify the interpretation of the three matrix slots at any assignment.
Equality and membership here can be arbitrary relations. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace SetProof.PartialImages
open Check Completion Coding FiniteProof SetLanguage

open Target.Rearrangement
variable {D V : Type} {E M : D → D → Prop}

def SingleOn (E M r : D → D → Prop) (a : D) :=
  ∀ x, M x a → ∀ y z, r x y → r x z → E y z

theorem singleAtAssignment (p : Matrix (Option V)) (ρ : V → D) (a : D) :
    Holds E M (single p none id) (place ρ a) ↔ SingleOn E M (binary E M p (place ρ a)) a := by
  apply forall_congr'
  intro x
  apply imp_congr Iff.rfl
  apply forall_congr'
  intro y
  apply forall_congr'
  intro z
  apply imp_congr
  · apply renamed
    rintro (_|(_|i)) <;> rfl
  apply imp_congr _ Iff.rfl
  apply renamed
  rintro (_|(_|i)) <;> rfl

theorem imageAt (p : Matrix (Option V)) (ρ : V → D) (a b : D) :
    Holds E M (image p (some none) none (up id)) (place (place ρ a) b) ↔
      ImageOf M (binary E M p (place ρ a)) a b := by
  apply forall_congr'
  intro y
  have k : Holds E M (contains p (some (some none)) none (up (up id)))
      (place (place (place ρ a) b) y) ↔ ∃ x, M x a ∧ binary E M p (place ρ a) x y := by
    apply exists_congr
    intro x
    apply and_congr Iff.rfl
    apply renamed
    rintro (_|(_|i)) <;> rfl
  exact ⟨fun h => ⟨fun t => k.mp (h.1 t),fun t => h.2 (k.mpr t)⟩,
    fun h => ⟨fun t => k.mpr (h.mp t),fun t => h.mpr (k.mp t)⟩⟩

theorem partialAtAssignment (p : Matrix (Option V)) (ρ : V → D) :
    Holds E M (withInput p) ρ ↔
      ∀ a, SingleOn E M (binary E M p (place ρ a)) a →
        ∃ b, ImageOf M (binary E M p (place ρ a)) a b :=
  forall_congr' fun a => imp_congr (singleAtAssignment p ρ a) (exists_congr fun b => imageAt p ρ a b)

end SetProof.PartialImages

end ReasonProblem.Diagrams.Reflection
