import ReasonProblem.Diagrams.DecisionsOnEveryTriple

/-! One comparison system is obtained by retaining just the answers
that persist. Each atom and its value in this system agree on some interval. -/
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

def answers (F : Axis s) (r : Row) : Row
  | .fork p (.fork x y) => Lasts F r (fun v => Weak (reading s (put F v)) p x y)
  | _ => False

theorem atQuestion : Weak (answers F r) p x y ↔
    Lasts F r (fun v => Weak (reading s (put F v)) p x y) := Iff.rfl

theorem permitted (F : Axis s) (r : Row) : Domain s (answers F r) := by
  intro p x y h
  obtain ⟨_,_,k⟩ := (atQuestion.mp h).exampleAt
  exact k.1

theorem survives (h : Lasts F r (fun v => Strict (reading s (put F v)) p x y)) :
    Strict (answers F r) p x y :=
  ⟨atQuestion.mpr (h.map fun _ t => t.1),
    fun k => (atQuestion.mp k).contradict (h.map fun _ t => t.2)⟩

theorem sync (F : Axis s) (g : Splits r) (p x y : Sign) :
    Lasts F r (fun v => Weak (answers F r) p x y ↔ Weak (reading s (put F v)) p x y) := by
  rcases decidedAt F g p y x with a|a
  · have h : Lasts F r (fun v => ¬Weak (reading s (put F v)) p x y) :=
      a.map fun _ t k => k.2 t
    exact h.map fun _ n => ⟨fun k => ((atQuestion.mp k).contradict h).elim,fun k => (n k).elim⟩
  exact a.map fun _ t => ⟨fun k => ⟨permitted F r _ _ _ k,t⟩,
    fun k => atQuestion.mpr (a.map fun _ i => ⟨k.1,i⟩)⟩

theorem agreeStrict (g : Splits r) (h : Strict (answers F r) p x y) :
    Lasts F r (fun v => Strict (reading s (put F v)) p x y) :=
  ((sync F g p x y).both (sync F g p y x)).map fun _ t =>
    ⟨t.1.mp h.1,fun k => h.2 (t.2.mpr k)⟩

theorem agreeDifference (g : Splits r) (h : Distinguish s (answers F r) x y) :
    Lasts F r (fun v => Distinguish s (reading s (put F v)) x y) := by
  obtain ⟨a,b,l,u,e⟩ := h
  exact ((sync F g x a b).both (sync F g y a b)).map fun _ t =>
    ⟨a,b,l,u,fun k => e (t.1.trans (k.trans t.2.symm))⟩

end Interval.Possibility

end ReasonProblem.Diagrams.Reflection
