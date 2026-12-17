import ReasonProblem.Diagrams.OneComparisonPerBit

/-! An implementation of the shorter reader which examines one branch.
The input is the finite list of primary answers already given. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Interval.Possibility
open Sign Space Line Formation CollectionRatioSyntax

namespace Calculated
open Quantity CollectionOrderSyntax

variable {s : Sign} (F : Axis s)

def resume (t : Count → Window → Replies → Action) (m : Count) (d : Window) :
    Replies → Action
  | .done => .ask F.A F.C d.mid
  | .send b w => t (next m) (update F m d b) w

def trace (n : Count) := Attach.iterate (fun _ d => lastQuestion F d) (resume F) n

def ask (u : Sign) := trace F u.label zero (.start F)

theorem action : ∀ n m d w, trace F n m d w = prompt (scan F n m d) w := by
  apply Attach.every
  · intro m d w
    cases w with
    | done => rfl
    | send b t => cases b <;> cases t <;> rfl
  intro n ih m d w
  cases w with
  | done => rfl
  | send b t => cases b <;> exact ih _ _ _

theorem allowed (u : Sign) (w : Replies) : permissible s (ask F u w) := by
  unfold ask
  rw [action]
  exact promptIsLegal (legal F u) w

theorem retrieved {r : Row} (g : Splits r) (u : Sign) :
    ∃ w b, Tree.Accepts (answers F r) (lookup F u) w ∧
      result (ask F u w) = some b ∧ Signals (r u) b := by
  obtain ⟨b,l,m⟩ := retrieves F g u
  obtain ⟨w,h,k⟩ := (Tree.byReplies _ _ _).mp m
  exact ⟨w,b,h,(congrArg result (action F _ _ _ _)).trans ((resultAt _ _).trans k),l⟩

end Calculated

end Interval.Possibility

end ReasonProblem.Diagrams.Reflection
