import ReasonProblem.Diagrams.AllTheAxioms

/-! Reduce each certificate to a finite conjunction of set axioms. The
classical instances have proofs of their relative truth, so can be omitted from
the demand on an interpretation. Different demands may have completely
different interpretations. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace SetProof.Completion
open Sign Check Coding
open FiniteProof hiding no

open Henkin

variable {p : Statement}

theorem actualCitations (h : Part assumptions p) :
    ∃ t, Part ZFC t ∧ ∀ R B, Reads R B t → Reads R B p := by
  induction h with
  | one g =>
    rcases g with k|k
    · exact ⟨_,.one k,fun _ _ => id⟩
    exact ⟨_,.one (.tested .empty),fun R B _ => casesHold R B k Empty.elim⟩
  | together _ _ l r =>
    obtain ⟨a,e,v⟩ := l
    obtain ⟨b,f,w⟩ := r
    exact ⟨.and a b,.together e f,fun R B h => ⟨v R B h.1,w R B h.2⟩⟩

def Finite := ∀ p, Part ZFC p → ∃ B, Deduction.Equality B ∧ Reads False B p

theorem compact : Consistent ↔ Finite := by
  constructor
  · intro h p k
    exact ⟨singleModel,equality,allPremises (oneReading.mp h) k⟩
  intro h
  apply finiteCheck.mpr
  rintro ⟨p,k,⟨d⟩⟩
  obtain ⟨t,g,u⟩ := actualCitations k
  obtain ⟨B,e,h⟩ := h t g
  exact sound e d Empty.elim (u False B h)

theorem assemble (h : Finite) : Relative False singleModel :=
  oneReading.mp (compact.mpr h)

def Consequence (p : Statement) := ∀ B, Deduction.Equality B → Ordinary B → B.Tests p
def FiniteOrdinary := ∀ p, Part ZFC p → ∃ B, Deduction.Equality B ∧ B.Tests p

variable (em : Space.ClassicalCases)

include em

theorem readings (B : Candidate) : Relative False B ↔ Ordinary B :=
  ⟨fun t p k => (ordinary em B p Empty.elim).mp (t p k),
    fun t p k => (ordinary em B p Empty.elim).mpr (t p k)⟩

theorem classicalCounter (p : Statement) :
    ¬Confirms p ↔ ∃ B, Deduction.Equality B ∧ Ordinary B ∧ ¬B.Tests p := by
  apply (counter p).trans
  apply exists_congr
  intro B
  exact and_congr Iff.rfl (and_congr (readings em B) (not_congr (ordinary em B p Empty.elim)))

theorem classicalComplete (p : Statement) : Confirms p ↔ Consequence p := by
  constructor
  · rintro ⟨_,g⟩ B e h
    exact soundZFC em e h g
  intro h
  rcases em (Confirms p) with k|k
  · exact k
  obtain ⟨B,e,s,n⟩ := (classicalCounter em p).mp k
  exact (n (h _ e s)).elim

theorem common : Consistent ↔ Ordinary singleModel := oneReading.trans (readings em _)

theorem model : Consistent ↔ ∃ B, Deduction.Equality B ∧ Ordinary B :=
  ⟨fun k => ⟨singleModel,equality,(common em).mp k⟩,fun ⟨_,e,s⟩ => consistentIf em e s⟩

theorem finite : Consistent ↔ FiniteOrdinary := by
  apply compact.trans
  apply forall_congr'
  intro p
  apply imp_congr Iff.rfl
  apply exists_congr
  intro B
  exact and_congr Iff.rfl (ordinary em B p Empty.elim)

theorem combine (h : FiniteOrdinary) : Ordinary singleModel :=
  (common em).mp ((finite em).mpr h)

end SetProof.Completion

end ReasonProblem.Diagrams.Reflection
