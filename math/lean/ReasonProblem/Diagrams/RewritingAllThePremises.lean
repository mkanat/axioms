import ReasonProblem.Diagrams.WritingConvertedPremises

/-! Process an entire tree of raw premise citations. On success its old
conjunction is recovered exactly. Failure occurs precisely when the old premise
reader failed. -/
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

variable {l r : Format}

theorem readyBefore (d : Option (Plan r .nil)) :
    (d.map ready).map Ready.before = d.map Plan.claim := by
  cases d <;> rfl

theorem joinBefore (a b : Option (Ready r)) :
    (two Ready.join a b).map Ready.before =
      two Formula.and (a.map Ready.before) (b.map Ready.before) := by
  cases a <;> cases b <;> rfl

namespace Rewrite
variable (c : Rewrite l r)

def leaf : Sign → Option (Ready r)
  | fork Ink.name i => leaveFixed r i
  | fork Ink.literal i => (c.test.closedPlan .nil i).map ready
  | fork Ink.pair i => (c.image.closedPlan .nil i).map ready
  | _ => none

theorem leafBefore (u : Sign) : (c.leaf u).map Ready.before = source l u := by
  cases u with
  | tip => rfl
  | fork a i =>
    cases a with
    | tip => exact fixedBefore _ _
    | fork x y =>
      cases x with
      | fork => rfl
      | tip =>
        cases y with
        | tip => exact (readyBefore _).trans (c.test.readsClosure _ _)
        | fork a b =>
          cases a with
          | fork => rfl
          | tip =>
            cases b with
            | tip => exact (readyBefore _).trans (c.image.readsClosure _ _)
            | fork => rfl

def process : Sign → Option (Ready r)
  | fork tip i => c.leaf i
  | fork (fork x y) b => Check.two Ready.join (process (fork x y)) (process b)
  | _ => none

theorem before (u : Sign) : (c.process u).map Ready.before = premises (source l) u := by
  induction u with
  | tip => rfl
  | fork a b p q =>
    cases a with
    | tip => exact c.leafBefore _
    | fork x y => exact (joinBefore _ _).trans (congrArg₂ (two Formula.and) p q)

end Rewrite

end SetProof.PartialImages

end ReasonProblem.Diagrams.Reflection
