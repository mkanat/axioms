import ReasonProblem.Diagrams.IntervalQuestions

/-! Finite trees for comparisons on an interval with three given answers. The
strict inference is valid even if its two subjects coincide. A repeated
description then refers to the original subject. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Interval
open Sign Space

namespace Axis

variable {s x y u v : Sign} {r : Row} {F : Axis s}

theorem mergeStrict (l : Lawful s r) (a : Strict r x u v) (b : Weak r y u v)
    (q : Ask s (bracket x y) u v) : Strict r (bracket x y) u v := by
  have n : ¬Weak r (bracket x y) v u := by
    intro k
    have d : ¬Space.Same s x y := fun h =>
      a.2 ((l.2.2.1 _ _ _ _ _ _ (same_reference h) (.self q.2.2.1) (.self q.2.1)).mp k)
    exact (l.2.2.2.2.1 _ _ _ _ d a.1 b q).2 a.2 k
  exact ⟨(l.2.1 _ _ _ q).resolve_right n,n⟩

theorem moveAnswer (l : Lawful s r) (e : Space.Same s x y)
    (g : Form s u) (h : Form s v) {t : Response} (k : answers r x u v t) :
    answers r y u v t := by
  have a := l.2.2.1 _ _ _ _ _ _ e (.self g) (.self h)
  have b := l.2.2.1 _ _ _ _ _ _ e (.self h) (.self g)
  cases t with
  | left => exact ⟨a.mp k.1,fun z => k.2 (b.mpr z)⟩
  | right => exact ⟨b.mp k.1,fun z => k.2 (a.mpr z)⟩
  | tie => exact ⟨a.mp k.1,b.mp k.2⟩

def record (F : Axis s) : Record :=
  .decide F.A F.U F.V .left (.decide F.B F.U F.V .right (.decide F.M F.U F.V .tie .blank))

def side : Bool → Response
  | false => .left
  | true => .right

inductive Evidence (F : Axis s) : Sign → Response → Type where
  | first : Evidence F F.A .left
  | second : Evidence F F.B .right
  | middle : Evidence F F.M .tie
  | move {x y t} : Space.Same s x y → Evidence F x t → Evidence F y t
  | together (d : Bool) {x y} : F.On (bracket x y) → Evidence F x (side d) →
      Evidence F y (side d) → Evidence F (bracket x y) (side d)
  | withTie (d : Bool) {x y} : F.On (bracket x y) → Evidence F x (side d) →
      Evidence F y .tie → Evidence F (bracket x y) (side d)

theorem Evidence.sound {t : Response} (k : F.Evidence x t) (l : Extends s r F.record) :
    answers r x F.U F.V t := by
  induction k with
  | first => exact l.2.1
  | second => exact l.2.2.1
  | middle => exact l.2.2.2.1
  | move e _ m => exact moveAnswer l.1 e F.formU F.formV m
  | together d h _ _ a b =>
    cases d with
    | false => exact mergeStrict l.1 a b.1 h.ask
    | true => exact mergeStrict l.1 a b.1 h.ask.reverse
  | withTie d h _ _ a b =>
    cases d with
    | false => exact mergeStrict l.1 a b.1 h.ask
    | true => exact mergeStrict l.1 a b.2 h.ask.reverse

theorem Evidence.apart (a : F.Evidence x .left) (b : F.Evidence y .right)
    (l : Extends s r F.record) : ¬Space.Same s x y :=
  fun e => (b.sound l).2 (((Evidence.move e a).sound l).1)

def Evidence.addMiddle {d : Bool} (a : F.Evidence x (side d)) (h : F.On x) :
    F.Evidence (bracket F.M x) (side d) :=
  .move (.swap h.form F.formM) (.withTie d (h.group F.onM) a .middle)

end Axis

end Interval

end ReasonProblem.Diagrams.Reflection
