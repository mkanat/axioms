import ReasonProblem.Diagrams.AReaderOfComparisons

/-! The same fixed reader works on every pattern. It discards one
primary and one secondary comparison per earlier position, then asks the
primary question for the requested writing. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Interval.Possibility
open Sign Space Line Formation CollectionRatioSyntax

open Quantity CollectionOrderSyntax

variable {s : Sign} {F : Axis s} {r : Row} {n : Count} {d : Window}
  {P Q : Ratio → Prop} {p x y z : Sign}

theorem survivesReply {b : Bool} (a : Lasts F r (fun v => Window.Reply F d (reading s (put F v)) b)) :
    Window.Reply F d (answers F r) b := by
  cases b
  · exact survives a
  exact survives a

theorem Stage.replies (h : Stage F r n d) (g : Splits r) {u : Sign} (i : u.label = n) :
    ∃ b k, Signals (r u) b ∧ Window.Reply F d (answers F r) b ∧
      Window.Reply F (d.select b) (answers F r) k ∧ Stage F r (next n) (d.advance b k) := by
  obtain ⟨e,a⟩ := move F g n d
  have t := h.step a
  obtain ⟨j,b,k,l,v,_,rfl⟩ := a
  cases Sign.exact_label j u (l.trans i.symm)
  exact ⟨b,k,v,survivesReply (t.lasts fun _ m => (h.ready.both m).1),
    survivesReply (t.lasts fun _ m => (h.ready.both m).2),t⟩

def Reader (F : Axis s) (u : Sign) := Tree.read F u.label (.start F)

theorem suffix (F : Axis s) (g : Splits r) : ∀ n, ∀ {m d u}, Stage F r m d →
    u.label = plus n m → ∃ b, Signals (r u) b ∧ Tree.Gives (answers F r) b (Tree.read F n d) := by
  apply Attach.every
  · intro m d u h a
    obtain ⟨b,_,k,l,_⟩ := h.replies g a
    exact ⟨b,k,Tree.follow (t := Tree.out) l rfl⟩
  intro n ih m d u h a
  obtain ⟨_,q⟩ := Sign.present m
  obtain ⟨b,k,_,l,w,t⟩ := h.replies g q
  obtain ⟨v,j,z⟩ := ih t (a.trans (Arithmetic.move m n).symm)
  exact ⟨v,j,Tree.follow (t := fun i => Tree.test F (d.select i)
    (fun j => Tree.read F n (d.advance i j))) l
    (Tree.follow (t := fun j => Tree.read F n (d.advance b j)) w z)⟩

theorem retrieves (F : Axis s) (g : Splits r) (u : Sign) :
    ∃ b, Signals (r u) b ∧ Tree.Gives (answers F r) b (Reader F u) :=
  suffix F g u.label Stage.base (Arithmetic.end_plus _).symm

theorem cost (n : Count) : Tree.cost n = next (plus n n) := by
  apply Attach.every (fun n => Tree.cost n = next (plus n n)) rfl _ n
  intro m h
  exact congrArg next (congrArg next (h.trans (Arithmetic.move m m).symm))

theorem legalReader (F : Axis s) (u : Sign) :
    Tree.Legal s (Reader F u) (next (plus u.label u.label)) :=
  (cost u.label) ▸ Tree.depth F u.label _ (Window.beginAt F)

end Interval.Possibility

end ReasonProblem.Diagrams.Reflection
