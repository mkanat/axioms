import ReasonProblem.Diagrams.PlansForIndividualMatrices

/-! The old formula is the first projection of a successful plan, and malformed
input stays malformed. Lift a matrix conversion through any number of parameter
binders. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace SetProof.PartialImages
open Check Completion Coding FiniteProof SetLanguage

open Henkin Sign
variable {V : Type} {s : Block V}

variable {r : Format} {i : InstanceReader}

structure Conversion (i : InstanceReader) (r : Format) where
  read : {V : Type} → (s : Block V) → Sign → Option (Plan r s)
  agrees : ∀ {V : Type} (s : Block V) u, (read s u).map Plan.claim = i V s u

namespace Conversion

def closedPlan (c : Conversion i r) : {V : Type} → (s : Block V) → Sign → Option (Plan r s)
  | _,s,fork tip t => c.read s t
  | _,s,fork (fork tip tip) t => (c.closedPlan (.more s) t).map Plan.bind
  | _,_,_ => none

theorem bindClaim (p : Option (Plan r (.more s))) :
    (p.map Plan.bind).map Plan.claim = (p.map Plan.claim).map Formula.all := by
  cases p <;> rfl

theorem readsClosure (c : Conversion i r) (s : Block V) (u : Sign) :
    (c.closedPlan s u).map Plan.claim = close i V s u := by
  induction u generalizing V with
  | tip => rfl
  | fork a u _ l =>
    cases a with
    | tip => exact c.agrees _ _
    | fork x y =>
      cases x with
      | fork => rfl
      | tip =>
        cases y with
        | fork => rfl
        | tip =>
          exact (bindClaim _).trans (congrArg (Option.map Formula.all) (l (.more s)))

end Conversion

structure Rewrite (l r : Format) where
  test : Conversion l.tests r
  image : Conversion l.images r

end SetProof.PartialImages

end ReasonProblem.Diagrams.Reflection
