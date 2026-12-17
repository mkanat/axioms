import ReasonProblem.Diagrams.AFileThatSuffices

/-! Compute a finite list of all possible proof questions.
Each revision on nested files requires a fresh proof for a different question.
This fact needs no decisions about the existence of proofs. -/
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

universe u v
variable {X : Type u} {Y : Type v}

namespace Plan

def questions : Plan X → Sign
  | .leaf _ => tip
  | .ask p next => fork (closed p) (Patterns.join (next true).questions (next false).questions)

def marked (b q : Sign) := ∃ w, Listed b w ∧ check classical q w = true

variable {b c d : Sign}

theorem keep (g : Grows b d) (q : Sign) (k : marked b q) : marked d q :=
  let ⟨w,m,u⟩ := k
  ⟨w,g _ m,u⟩

theorem gains (a : Plan X) (g : Grows b d) (k : a.run b ≠ a.run d) :
    ∃ q, Listed a.questions q ∧ ¬marked b q ∧ marked d q := by
  induction a with
  | leaf => exact (k rfl).elim
  | ask p t ih =>
    rw [run,run] at k
    cases e : Found p b with
    | true =>
      rw [e,g.keeps e] at k
      obtain ⟨q,m,u⟩ := ih true k
      exact ⟨q,.more _ (Patterns.joined.mpr (.inl m)),u⟩
    | false =>
      cases l : Found p d with
      | true =>
        exact ⟨_,.here _ _,fun m => Bool.false_ne_true (e.symm.trans (found.mpr m)),found.mp l⟩
      | false =>
        rw [e,l] at k
        obtain ⟨q,m,u⟩ := ih false k
        exact ⟨q,.more _ (Patterns.joined.mpr (.inr m)),u⟩

theorem different {q r : Sign} (t : marked b q) (g : Grows b c) (v : ¬marked c r) : q ≠ r :=
  fun e => v (e ▸ keep g q t)

end Plan

end SetProof.Completion.Revision

end ReasonProblem.Diagrams.Reflection
