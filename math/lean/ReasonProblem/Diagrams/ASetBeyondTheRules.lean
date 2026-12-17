import ReasonProblem.Diagrams.ReadingGeneratedObjects

/-! Separate a subset of the code space which differs from the result
of every finite construction. The formula is meaningful even at a code
with several results or with no result. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Target.Generation
open Sign Carrier SelfNames

variable {U : Universe} [Fragment U] {K : Carrier U}

namespace System
variable {P : System U}

variable (P : System U) (K : Carrier U)

def excludes (s : Obj U) := ∀ v, P.Result K s v → ¬s ∈ᵛ v

theorem excludesFormula : Property (P.excludes K) := by
  intro C s h
  unfold excludes
  apply Says.forallAll
  exact (P.resultFormula K h.old (.here _)).imp (h.old.mem (.here _)).not

def missing := cut (P.space K) (P.excludes K) (Property.form (P.excludesFormula K))

theorem within : P.missing K ∈ᵛ power (P.space K) :=
  powerAt.mpr fun _ h => (cutAt.mp h).1

variable {P K} {s v : Obj U}

theorem Reads.disagrees (h : P.Reads K s v) : s ∈ᵛ P.missing K ↔ ¬s ∈ᵛ v := by
  apply cutAt.trans
  exact ⟨fun t => t.2 v h.2.1,fun t => ⟨h.1,fun w k m => t (m.right (h.2.2 w k))⟩⟩

theorem Forced.differs (K : Carrier U) (h : P.Forced v) :
    ∃ s, s ∈ᵛ P.space K ∧ (s ∈ᵛ P.missing K ↔ ¬s ∈ᵛ v) := by
  obtain ⟨s,a⟩ := h.reads K
  exact ⟨s,a.1,a.disagrees⟩

theorem notForced (K : Carrier U) (P : System U) : ¬P.Forced (P.missing K) := by
  intro h
  obtain ⟨_,_,k⟩ := h.differs K
  exact opposite _ k

theorem notGenerated (K : Carrier U) (d : P.Unique) : ¬P.Generated (P.missing K) :=
  fun h => notForced K P (h.forced d)

theorem omission (d : P.Unique) : ∃ x, ¬P.Generated x := by
  obtain ⟨k⟩ := carrier (U := U)
  exact ⟨_,notGenerated k d⟩

end System

end Target.Generation

end ReasonProblem.Diagrams.Reflection
