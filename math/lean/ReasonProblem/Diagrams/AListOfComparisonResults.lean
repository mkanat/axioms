import ReasonProblem.Diagrams.TruthAndProofAreTwoQuestions

/-! Replay only the branch actually taken. No table of preselected
Boolean replies to all questions is required. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Interval.Possibility
open Sign Space Line Formation CollectionRatioSyntax

inductive Replies where
  | done
  | send (b : Bool) (tail : Replies)

namespace Tree

def replay : Tree → Replies → Option Bool
  | .out b,.done => some b
  | .ask _ _ _ l _,.send true w => replay l w
  | .ask _ _ _ _ r,.send false w => replay r w
  | _,_ => none

def Accepts (r : Row) : Tree → Replies → Prop
  | .out _,.done => True
  | .ask p x y l _,.send true w => Strict r p x y ∧ Accepts r l w
  | .ask p x y _ t,.send false w => Strict r p y x ∧ Accepts r t w
  | _,_ => False

theorem byReplies (t : Tree) (r : Row) (b : Bool) :
    Gives r b t ↔ ∃ w, Accepts r t w ∧ replay t w = some b := by
  induction t with
  | out a =>
    refine ⟨fun h => ⟨.done,trivial,congrArg some h⟩,?_⟩
    rintro (⟨_|⟨_,_⟩,k,h⟩)
    · exact Option.some.inj h
    exact False.elim k
  | ask p x y l h i j =>
    constructor
    · rintro (⟨t,k⟩|⟨t,k⟩)
      · obtain ⟨w,a,g⟩ := i.mp k
        exact ⟨.send true w,⟨t,a⟩,g⟩
      obtain ⟨w,a,g⟩ := j.mp k
      exact ⟨.send false w,⟨t,a⟩,g⟩
    rintro ⟨w,k,v⟩
    cases w with
    | done => exact False.elim k
    | send m t =>
      cases m
      · exact .inr ⟨k.1,j.mpr ⟨t,k.2,v⟩⟩
      exact .inl ⟨k.1,i.mpr ⟨t,k.2,v⟩⟩

end Tree

end Interval.Possibility

end ReasonProblem.Diagrams.Reflection
