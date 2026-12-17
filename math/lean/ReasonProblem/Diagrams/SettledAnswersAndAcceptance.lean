import ReasonProblem.Diagrams.ReachingTheRequestedAddress

/-! With consistency, ordinary settling at either bit gives
the corresponding positive or negative acceptance. The equivalence with
doubly negated settling does not assume case splits about proofs. -/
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

variable {p : Line} {b : Bool}

theorem fromAnswer (h : (question p).Settles b) : work.Accept (chooses p b) :=
  Cover.collapse (h.sound (valid p))

theorem neverBoth (g : Check.Consistent) (a : work.Accept p) (b : work.Accept (no p)) : False :=
  Task.Accept.conflict (ready (safe.mp g)) a b

theorem yesLimit (g : Check.Consistent) (p : Line) :
    work.Accept p ↔ ¬¬(question p).Settles true := by
  constructor
  · intro k t
    apply (valid p).cover
    rintro ⟨b,h,q⟩
    cases b
    · exact neverBoth g k q
    exact t h
  intro t
  exact Cover.collapse (fun k => t fun h => k (fromAnswer h))

theorem noLimit (g : Check.Consistent) (p : Line) :
    ¬work.Accept p ↔ ¬¬(question p).Settles false := by
  constructor
  · intro k t
    apply (valid p).cover
    rintro ⟨b,h,q⟩
    cases b
    · exact t h
    exact k q
  exact fun t a => t fun h => neverBoth g a (fromAnswer h)

theorem actual (d : ProofCases) (g : Check.Consistent) (p : Line) :
    work.Accept p ↔ (question p).Settles true := by
  refine ⟨fun k => ?_,fromAnswer⟩
  obtain ⟨b,e,t⟩ := (valid p).eventually d
  cases b
  · exact (neverBoth g k t).elim
  exact e

end SetProof.Completion.Revision

end ReasonProblem.Diagrams.Reflection
