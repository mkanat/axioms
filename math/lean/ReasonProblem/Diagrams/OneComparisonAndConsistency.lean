import ReasonProblem.Diagrams.ALegalQuestionForOneEquality

/-! At one fixed legal question the eventual
weak preference for C is equivalent to consistency. The opposite
preference is equivalent to the existence of a checked contradiction.
These two implications in each direction require no proof cases. -/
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

theorem preparedBy : Eventually (fun n => Revision.prepared (requests n)) :=
  let ⟨b,k⟩ := firstThree
  (covers b).map fun _ h => k _ h

theorem trialReply (F : Axis s) :
    Eventually (fun n => Window.Reply F (window F) (trial F n) (!(Found fourthTest (requests n)))) := by
  apply (preparedBy.both ((late F F.A F.C (mark F)).both (late F F.A (mark F) F.C))).map
  rintro n ⟨t,k,l⟩
  have g := firstAnswer F t
  cases e : Found fourthTest (requests n) <;> rw [e] at g
  · exact ⟨k.mp g.1,fun v => g.2 (l.mpr v)⟩
  exact ⟨l.mp g.1,fun v => g.2 (k.mpr v)⟩

theorem noProof (F : Axis s) :
    Weak (forecast F) F.A F.C (mark F) ↔ Consistent := by
  constructor
  · intro h
    apply safe.mpr
    intro t
    have k : (bit fourthTest).Settles true := affirmative.mpr (fourthIff.mpr t)
    obtain ⟨b,u⟩ := k
    obtain ⟨n,v,l,m⟩ := ((trialReply F).both ((covers b).both h)).exampleAt
    have e : Found fourthTest (requests n) = true := u _ l
    rw [e] at v
    exact v.2 m
  intro g
  apply (trialReply F).map
  intro n h
  rw [absent (fourth g)] at h
  exact h.1

theorem hasProof (F : Axis s) :
    Weak (forecast F) F.A (mark F) F.C ↔ Confirms .bot := by
  constructor
  · intro h
    obtain ⟨n,v,l⟩ := ((trialReply F).both h).exampleAt
    cases e : Found fourthTest (requests n) with
    | false =>
      rw [e] at v
      exact (v.2 l).elim
    | true => exact fourthIff.mp (foundProof e)
  intro t
  have k : (bit fourthTest).Settles true := affirmative.mpr (fourthIff.mpr t)
  obtain ⟨b,u⟩ := k
  apply ((trialReply F).both (covers b)).map
  rintro n ⟨v,l⟩
  have e : Found fourthTest (requests n) = true := u _ l
  rw [e] at v
  exact v.1

end Interval.Possibility.Approximate

end ReasonProblem.Diagrams.Reflection
