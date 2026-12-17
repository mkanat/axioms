import ReasonProblem.Diagrams.APlanAtEveryAddress

/-! If a contradiction has a checked proof every proof
question has a positive answer. Thus every attempted positive extension
of a condition is rejected. This concerns the behavior of the algorithm
and does not use any model of the premises. -/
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

universe u

variable (k : Confirms .bot)
include k

theorem allProofs (p : Statement) : Confirms p :=
  (verifiesZFC p).mpr (entails ((verifiesZFC _).mp k) (.absurd .given))

theorem allRejected (s : Sign) (c : Line) :
    (process s c).Valid (fun t => t.2 = false) := by
  unfold process
  cases Patterns.isEqual (code (uncode id s) id) s with
  | isFalse => exact rfl
  | isTrue => exact ⟨fun _ => rfl,fun u => (u (allProofs k _)).elim⟩

theorem rejected (p : Line) (s : Sign) (c : Line) :
    (walk p s c).Valid (fun t => t.2 = false) := by
  induction s generalizing c with
  | tip => exact rfl
  | fork i s _ ih =>
    rw [walk]
    apply (allRejected k i c).thenDo
    intro v l
    apply (ih v.1).thenDo
    intro t r
    unfold carry
    cases Patterns.isEqual (code p id) i
    · exact r
    exact l

theorem allNo (p : Line) : (question p).Settles false := by
  have h : (question p).Valid (fun t => t = false) := by
    apply (reaches p (code p id) work.firstState .here).thenDo
    intro a _
    apply (rejected k p a.1 a.2).thenDo
    exact fun _ e => e
  obtain ⟨v,t,rfl⟩ := h.eventually (fun q => .inl (allProofs k q))
  exact t

end SetProof.Completion.Revision

end ReasonProblem.Diagrams.Reflection
