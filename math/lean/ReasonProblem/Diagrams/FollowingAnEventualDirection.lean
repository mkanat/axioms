import ReasonProblem.Diagrams.OneSequenceOfFinitePlacements

/-! A direction which holds eventually rules out
the opposite strict direction. Induction on a legal reader leaves only one
possible output among all its successful runs sufficiently far along. -/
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

variable {p x y : Sign}

theorem lateWeak (h : Weak (forecast F) p x y) :
    Eventually (fun n => Weak (current F n) p x y) :=
  ((late F p x y).both h).map fun _ e => e.1.mpr e.2

def Only (F : Axis s) (t : Tree) :=
  ∃ b, Eventually (fun n => ∀ v, Tree.Gives (current F n) v t → b = v)

theorem onlyOne (h : Total s (forecast F)) {t : Tree} (m : Tree.Legal s t n) :
    Only F t := by
  induction m with
  | out => exact ⟨_,.fromNow fun _ _ g => g⟩
  | @ask p x y l r _ a _ _ _ _ _ left right =>
    rcases h p x y a with w|w
    · obtain ⟨b,k⟩ := left
      refine ⟨b,((lateWeak w).both k).map ?_⟩
      rintro i ⟨e,g⟩ v (⟨_,u⟩|⟨t,_⟩)
      · exact g _ u
      exact (t.2 e).elim
    obtain ⟨b,k⟩ := right
    refine ⟨b,((lateWeak w).both k).map ?_⟩
    rintro i ⟨e,g⟩ v (⟨t,_⟩|⟨_,u⟩)
    · exact (t.2 e).elim
    exact g _ u

def StableAt (u : Sign) (b : Bool) :=
  Eventually (fun n => guess (requests n) u = b)

theorem terminal (h : Total s (forecast F)) (u : Sign) : ∃ b, StableAt u b := by
  obtain ⟨b,k⟩ := onlyOne h (legalReader F u)
  refine ⟨b,k.map ?_⟩
  intro n l
  obtain ⟨v,q,t⟩ := retrieves F (definite (requests n)) u
  exact (same_answer q.symm).trans (l v t).symm

end Interval.Possibility.Approximate

end ReasonProblem.Diagrams.Reflection
