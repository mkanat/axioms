import ReasonProblem.Diagrams.FollowingAnEventualDirection

/-! Every witness to a proof occurs eventually.
A permanent negative report excludes each such witness. Permanent
affirmative reports already give checked witnesses. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Interval.Possibility.Approximate
open Sign Space Line Formation CollectionRatioSyntax
open Quantity CollectionOrderSyntax SetProof Completion Revision

variable {s : Sign} {F : Axis s} {n : Count} {b c d : Sign} {a : Record}

open Check

theorem onSequence {u : Sign} {v : Bool} (t : (plan u).Settles v) : StableAt u v :=
  let ⟨b,h⟩ := t
  (covers b).map fun _ e => h _ e

theorem wasFound (p : Statement) (n : Count) :
    guess (requests n) (proofAddress p) = Found p (requests n) := by
  unfold guess
  rw [proofPlan]
  rfl

theorem presence (p : Statement) : StableAt (proofAddress p) true ↔ Confirms p := by
  refine ⟨fun h => ?_,fun t => onSequence ?_⟩
  · obtain ⟨n,e⟩ := Eventually.exampleAt h
    exact foundProof ((wasFound p n).symm.trans e)
  rw [proofPlan]
  exact affirmative.mpr t

theorem absence (p : Statement) : StableAt (proofAddress p) false ↔ ¬Confirms p := by
  constructor
  · intro h t
    obtain ⟨_,u,v⟩ := (Eventually.both h ((presence p).mpr t)).exampleAt
    exact Bool.false_ne_true (u.symm.trans v)
  exact fun k => Eventually.fromNow (fun n => (wasFound p n).trans (absent k _))

theorem caseCondition : (∀ u, ∃ v, StableAt u v) ↔ ProofCases := by
  constructor
  · intro h p
    obtain ⟨v,k⟩ := h (proofAddress p)
    cases v
    · exact .inr ((absence p).mp k)
    exact .inl ((presence p).mp k)
  exact fun d u => let ⟨_,t⟩ := proofIff.mp d u
                   ⟨_,onSequence t⟩

theorem fromTotal (h : Total s (forecast F)) : ProofCases :=
  caseCondition.mp (terminal h)

end Interval.Possibility.Approximate

end ReasonProblem.Diagrams.Reflection
