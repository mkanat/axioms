import ReasonProblem.Diagrams.AllTheAnswersTogether

/-! Verify the comparison laws which concern any fixed finite group of
questions. Both the antecedents and conclusions agree on a common interval. -/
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

variable (F) (g : Splits r)
include g

theorem complete : Total s (answers F r) := by
  intro p x y t
  obtain ⟨_,a,l,k⟩ := ((sync F g p x y).both (sync F g p y x)).exampleAt
  exact ((lawfulAt F a).2.1 p x y t).imp l.mpr k.mpr

theorem invariant : Congruent s (answers F r) := by
  intro p x y q t u h i j
  obtain ⟨_,a,l,k⟩ := ((sync F g p x y).both (sync F g q t u)).exampleAt
  exact l.trans (((lawfulAt F a).2.2.1 _ _ _ _ _ _ h i j).trans k.symm)

theorem transitive : Space.Transitive s (answers F r) := by
  intro p x y z h i j
  obtain ⟨_,a,⟨l,k⟩,m⟩ :=
    (((sync F g p x y).both (sync F g p y z)).both (sync F g p x z)).exampleAt
  exact m.mpr ((lawfulAt F a).2.2.2.1 _ _ _ _ (l.mp h) (k.mp i) j)

theorem agreement : Agrees s (answers F r) := by
  intro p q x y t h i j
  have a := ((sync F g p x y).both (sync F g q x y)).both (sync F g (bracket p q) x y)
  have b := (sync F g p y x).both (sync F g (bracket p q) y x)
  obtain ⟨_,k,⟨⟨l,m⟩,n⟩,u,w⟩ := (a.both b).exampleAt
  have d := (lawfulAt F k).2.2.2.2.1 _ _ _ _ t (l.mp h) (m.mp i) j
  exact ⟨n.mpr d.1,fun e h => d.2 (fun z => e (u.mpr z)) (w.mp h)⟩

theorem balance : Balanced s (answers F r) := by
  intro x y
  constructor
  · intro h
    obtain ⟨_,k,l⟩ := (sync F g (bracket x y) x y).exampleAt
    exact l.mpr (((lawfulAt F k).2.2.2.2.2.2.1 x y).1 h)
  intro h d m
  obtain ⟨_,k,l,u⟩ := ((agreeDifference g d).both (sync F g x y (bracket x y))).exampleAt
  exact ((lawfulAt F k).2.2.2.2.2.2.1 x y).2 h l (u.mp m)

end Interval.Possibility

end ReasonProblem.Diagrams.Reflection
