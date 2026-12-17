import ReasonProblem.Diagrams.WritingTheComparisonWithoutCalculations

/-! Given any proposed length of further search
as a function of its starting step, compute a starting step after a
prescribed bound on which the requested initial bits stay fixed. -/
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

variable {k m : Count}

def spanOf : Sign → Count
  | tip => zero
  | fork i t => plus (next i.label) (spanOf t)

theorem enough (b : Sign) (l : spanOf b ≤ₙ n) : Grows b (requests n) := by
  induction b with
  | tip => exact fun i t => (initially i t).elim
  | fork i t _ ih =>
    intro j v
    rcases Patterns.listed.mp v with rfl|u
    · exact ((addresses n).2 _).mpr ((le_sum _ _).chain l)
    exact ih ((le_sum_right _ _).chain l) j u

theorem longer (t : n ≤ₙ m) : Grows (requests n) (requests m) :=
  fun i l => ((addresses m).2 i).mpr ((((addresses n).2 i).mp l).then_le t)

def initialStep (k : Count) (b : Sign) := plus k (spanOf b)

def tryMore (k : Count) (f : Count → Count) (b : Sign) :=
  let n := initialStep k b
  requests (plus n (f n))

theorem extendsFile (k : Count) (f : Count → Count) (b : Sign) : Grows b (tryMore k f b) :=
  enough b ((le_sum_right _ _).chain (le_sum _ _))

def chosenFile (k : Count) (f : Count → Count) :=
  prepare k (tryMore k f) tip

def startStep (k : Count) (f : Count → Count) :=
  initialStep k (chosenFile k f)

theorem range (k : Count) (f : Count → Count) :
    let n := startStep k f
    k ≤ₙ n ∧ ∀ m, n ≤ₙ m → m ≤ₙ plus n (f n) →
      Before (provisional (chosenFile k f)) (provisional (requests m)) k := by
  refine ⟨le_sum _ _,fun m l t => ?_⟩
  exact (prepared k (extendsFile k f) tip).2 _ (enough _ ((le_sum_right _ _).chain l)) (longer t)

end Interval.Possibility.Approximate

end ReasonProblem.Diagrams.Reflection
