import ReasonProblem.Diagrams.ACommonBoundForARecord

/-! Unpack the two bound places of Replacement in an arbitrary
interpretation. The input is the older place and the output is the newest. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Target.Rearrangement
open FiniteProof Henkin SetProof

open Coding
variable {D V : Type} {E M : D → D → Prop}

def TotalSingle (E M r : D → D → Prop) (a : D) :=
  ∀ x, M x a → (∃ y, r x y) ∧ ∀ y z, r x y → r x z → E y z

def ImageOf (M r : D → D → Prop) (a b : D) :=
  ∀ y, M y b ↔ ∃ x, M x a ∧ r x y

def Replaces (E M r : D → D → Prop) :=
  ∀ a, TotalSingle E M r a → ∃ b, ImageOf M r a b

def binary (E M : D → D → Prop) (p : Formula (Option (Option V))) (ρ : V → D) (x y : D) :=
  Holds E M p (place (place ρ x) y)

theorem functions (p : Formula (Option (Option V))) (ρ : V → D) (a : D) :
    Holds E M (SetLanguage.functional p none some) (place ρ a) ↔
      TotalSingle E M (binary E M p ρ) a := by
  apply forall_congr'
  intro x
  apply imp_congr Iff.rfl
  apply and_congr
  · apply exists_congr
    intro y
    apply renamed
    rintro (_|(_|i)) <;> rfl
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

theorem images (p : Formula (Option (Option V))) (ρ : V → D) (a b : D) :
    Holds E M (SetLanguage.image p (some none) none (fun i => some (some i)))
      (place (place ρ a) b) ↔ ImageOf M (binary E M p ρ) a b := by
  apply forall_congr'
  intro y
  have k : Holds E M (.ex (.and (.member none (some (some (some none))))
      (SetLanguage.atTwo p none (some none) (fun i => some (some (some (some i)))))))
      (place (place (place ρ a) b) y) ↔ ∃ x, M x a ∧ binary E M p ρ x y := by
    apply exists_congr
    intro x
    apply and_congr Iff.rfl
    apply renamed
    rintro (_|(_|i)) <;> rfl
  exact ⟨fun h => ⟨fun t => k.mp (h.1 t),fun t => h.2 (k.mpr t)⟩,
    fun h => ⟨fun t => k.mpr (h.mp t),fun t => h.mpr (k.mp t)⟩⟩

theorem replacementAt (p : Formula (Option (Option V))) (ρ : V → D) :
    Holds E M (SetLanguage.replacement p) ρ ↔ Replaces E M (binary E M p ρ) :=
  forall_congr' fun a => imp_congr (functions p ρ a) (exists_congr fun b => images p ρ a b)

end Target.Rearrangement

end ReasonProblem.Diagrams.Reflection
