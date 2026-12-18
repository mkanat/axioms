import ReasonProblem.Diagrams.SeparationFromPartialImages

/-! At each parameter context, the single partial scheme implies both ordinary
schemes. The reverse direction uses the ordinary schemes with one more
parameter. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace SetProof.PartialImages
open Check Completion Coding FiniteProof SetLanguage

open Henkin
variable {D V : Type} {E M : D → D → Prop}

theorem testAtAssignment (q : Matrix V) (ρ : V → D) :
    Holds E M (testWithInput q) ρ ↔
      ∀ a, ∃ b, ∀ z, M z b ↔ M z a ∧ Holds E M q (place (place ρ a) z) := by
  apply forall_congr'
  intro a
  apply exists_congr
  intro b
  apply forall_congr'
  intro z
  have k : Holds E M (atOne q none (up (up id))) (place (place (place ρ a) b) z) ↔
      Holds E M q (place (place ρ a) z) := by
    apply renamed
    rintro (_|i) <;> rfl
  exact ⟨fun h => ⟨fun t => (and_congr Iff.rfl k).mp (h.1 t),
    fun t => h.2 ((and_congr Iff.rfl k).mpr t)⟩,
    fun h => ⟨fun t => (and_congr Iff.rfl k).mpr (h.mp t),
    fun t => h.mpr ((and_congr Iff.rfl k).mp t)⟩⟩

def BothSchemes (B : Candidate) :=
  ∀ {V : Type} (ρ : V → B.D),
    (∀ q, Holds B.eq B.mem (SetLanguage.separation q) ρ) ∧
    (∀ p, Holds B.eq B.mem (SetLanguage.replacement p) ρ)

def PartialScheme (B : Candidate) :=
  ∀ {V : Type} (ρ : V → B.D) p, Holds B.eq B.mem (withInput p) ρ

theorem sameSchemes (B : Candidate) (e : Deduction.Equality B) :
    BothSchemes B ↔ PartialScheme B := by
  constructor
  · intro h V ρ p
    apply Deduction.sound B ρ e (useInput p)
    exact ⟨fun a => (h (place ρ a)).2 _,fun a => (h (place ρ a)).1 _⟩
  intro h V ρ
  exact ⟨fun q => Deduction.sound B ρ e (separate q) (h ρ _),
    fun p => Deduction.sound B ρ e (recover p) (h ρ _)⟩

end SetProof.PartialImages

end ReasonProblem.Diagrams.Reflection
