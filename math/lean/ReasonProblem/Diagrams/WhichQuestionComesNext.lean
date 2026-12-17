import ReasonProblem.Diagrams.FollowingOneBranch

/-! Given just the prefix of replies, produce the next actual question,
the final answer, or a rejection for extra replies. Only the chosen branch
is built. No calculations on placements occur in this program. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Interval.Possibility
open Sign Space Line Formation CollectionRatioSyntax

inductive Action where
  | ask (p x y : Sign)
  | finish (b : Bool)
  | extra

def prompt : Tree → Replies → Action
  | .out b,.done => .finish b
  | .out _,.send _ _ => .extra
  | .ask p x y _ _,.done => .ask p x y
  | .ask _ _ _ l _,.send true w => prompt l w
  | .ask _ _ _ _ t,.send false w => prompt t w

variable {s : Sign} (F : Axis s)

def lastQuestion (d : Window) : Replies → Action
  | .done => .ask F.A F.C d.mid
  | .send b .done => .finish b
  | .send _ (.send _ _) => .extra

def earlierQuestion (t : Window → Replies → Action) (d : Window) : Replies → Action
  | .done => .ask F.A F.C d.mid
  | .send b .done => .ask F.A F.C (d.select b).mid
  | .send b (.send k w) => t (d.advance b k) w

def request (n : Count) := Attach.iterate (lastQuestion F) (earlierQuestion F) n

def examine (u : Sign) := request F u.label (.start F)

theorem prompts : ∀ n d w, request F n d w = prompt (Tree.read F n d) w := by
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

def permissible (s : Sign) : Action → Prop
  | .ask p x y => Ask s p x y ∧ Built s p ∧ Built s x ∧ Built s y
  | _ => True

theorem promptIsLegal {n : Count} {t : Tree} (l : Tree.Legal s t n) (w : Replies) :
    permissible s (prompt t w) := by
  induction l generalizing w with
  | out => cases w <;> exact trivial
  | ask g a b h _ _ left right =>
    cases w with
    | done => exact ⟨g,a,b,h⟩
    | send i t =>
      cases i
      · exact right t
      exact left t

theorem legalPrompt (u : Sign) (w : Replies) : permissible s (examine F u w) := by
  unfold examine
  rw [prompts]
  exact promptIsLegal (legalReader F u) w

def result : Action → Option Bool
  | .finish b => some b
  | _ => none

theorem resultAt (t : Tree) (w : Replies) : result (prompt t w) = Tree.replay t w := by
  induction t generalizing w with
  | out => cases w <;> rfl
  | ask _ _ _ _ _ l r =>
    cases w with
    | done => rfl
    | send b k =>
      cases b
      · exact r k
      exact l k

theorem resultOn (u : Sign) (w : Replies) : result (examine F u w) = replay F u w :=
  (congrArg result (prompts F _ _ _)).trans ((resultAt _ _).trans (follows F _ _ _).symm)

end Interval.Possibility

end ReasonProblem.Diagrams.Reflection
