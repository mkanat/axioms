import ReasonProblem.Diagrams.IfTheCheckerAcceptsAContradiction

/-! Use just reflexivity of the blank name. Its provisional
answer cannot settle at no exactly when the proof checker is consistent.
This equivalence requires no assumption about cases for proof existence. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace SetProof.Completion.Revision
open Sign Check Coding Space Approximation
open Henkin (Block)
open FiniteProof hiding no

def reflexive : Line := .equal tip tip

theorem acceptsIt : work.Accept reflexive := equality.refl tip

theorem oneBit : Consistent ↔ ¬(question reflexive).Settles false :=
  ⟨fun g h => neverBoth g acceptsIt (fromAnswer h),
    fun h => safe.mpr (fun k => h (allNo k reflexive))⟩

theorem oneYes (g : ProofCases) : Consistent ↔ (question reflexive).Settles true :=
  ⟨fun h => (actual g h _).mp acceptsIt,
    fun s => oneBit.mpr (fun t => Bool.false_ne_true (t.unique s))⟩

theorem oneDouble : Consistent ↔ ¬¬(question reflexive).Settles true :=
  ⟨fun h => (yesLimit h _).mp acceptsIt,
    fun t => oneBit.mpr (fun s => t (fun k => Bool.false_ne_true (s.unique k)))⟩

theorem sameCondition :
    (∀ u, ∃ b, (plan u).Settles b) ∧ (question reflexive).Settles true ↔
      ProofCases ∧ Consistent :=
  ⟨fun ⟨h,k⟩ => ⟨proofIff.mpr h,(oneYes (proofIff.mpr h)).mpr k⟩,
    fun ⟨d,g⟩ => ⟨proofIff.mp d,(oneYes d).mp g⟩⟩

end SetProof.Completion.Revision

end ReasonProblem.Diagrams.Reflection
