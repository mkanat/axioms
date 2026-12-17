import ReasonProblem.Diagrams.AListOfComparisonResults

/-! The executable reader never constructs both subtrees. It traverses
a finite writing using comparisons in pairs and asks for one last reply.
Here a reply is accepted only with the corresponding strict comparison. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Interval.Possibility
open Sign Space Line Formation CollectionRatioSyntax

def finalReply (_ : Window) : Replies → Option Bool
  | .send b .done => some b
  | _ => none

def progress (t : Window → Replies → Option Bool) (d : Window) : Replies → Option Bool
  | .send b (.send k w) => t (d.advance b k) w
  | _ => none

def follow (n : Count) := Attach.iterate finalReply progress n

variable {s : Sign}

def replay (F : Axis s) (u : Sign) (w : Replies) := follow u.label (.start F) w

theorem follows (F : Axis s) : ∀ n d w, follow n d w = Tree.replay (Tree.read F n d) w := by
  apply Attach.every
  · intro d w
    cases w with
    | done => rfl
    | send b t => cases b <;> cases t <;> rfl
  intro n ih d w
  cases w with
  | done => rfl
  | send b t =>
    cases t with
    | done => cases b <;> rfl
    | send k u => cases b <;> cases k <;> exact ih _ _

theorem replayed (F : Axis s) (r : Row) (u : Sign) (b : Bool) :
    Tree.Gives r b (Reader F u) ↔
      ∃ w, Tree.Accepts r (Reader F u) w ∧ replay F u w = some b := by
  apply (Tree.byReplies _ _ _).trans
  apply exists_congr
  intro w
  unfold replay Reader
  rw [follows]

theorem finiteReplies (F : Axis s) {r : Row} (g : Splits r) (u : Sign) :
    ∃ w b, Tree.Accepts (answers F r) (Reader F u) w ∧
      replay F u w = some b ∧ Signals (r u) b := by
  obtain ⟨b,l,m⟩ := retrieves F g u
  obtain ⟨w,h,k⟩ := (replayed _ _ _ _).mp m
  exact ⟨w,b,h,k,l⟩

end Interval.Possibility

end ReasonProblem.Diagrams.Reflection
