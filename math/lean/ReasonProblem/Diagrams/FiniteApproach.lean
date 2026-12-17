import ReasonProblem.Diagrams.LineReadings

/-! Repeatedly pair a description with a fixed endpoint. For each requested
precision a finite description suffices. Both original supports remain
available for Participation. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Interval
open Sign Space

namespace Line
open CollectionRatioSyntax Formation

open Quantity CollectionOrderSyntax
variable {p x y : Ratio} {s z a b i : Sign} {n : Count}

theorem stepBound (n : Count) : Ratio.eps n ≤ᵣ Ratio.eps (next n) +ᵣ Ratio.eps (next n) := by
  have h : next n ≤ₙ Ratio.half n := by
    change next n ≤ₙ plus n (times (next zero) (next n))
    rw [one_times]
    exact le_sum_right _ _
  have t := Ratio.smaller h
  exact (Ratio.two_parts n).2.chain (t.add t)

theorem contract (h : Near x y n) : Near x (mean y x) (next n) := by
  have doubledStep (u : Ratio) : u +ᵣ u +ᵣ Ratio.eps n ≤ᵣ
      (u +ᵣ Ratio.eps (next n)) +ᵣ (u +ᵣ Ratio.eps (next n)) :=
    ((Ratio.refl _).add (stepBound n)).chain (Ratio.four _ _ _ _).1
  constructor
  · apply Formation.smaller
    have e := (Ratio.flip_add x x).1.chain ((Ratio.refl x).add h.1)
    apply e.chain
    apply (Ratio.assoc_add _ _ _).2.chain
    apply (((Ratio.flip_add x y).1.chain (doubled y x).2).add (Ratio.refl _)).chain
    exact doubledStep _
  apply Formation.smaller
  apply (doubled y x).1.chain
  exact ((Ratio.flip_add _ _).1.chain ((Ratio.refl _).add h.2)).chain
    ((Ratio.assoc_add _ _ _).2.chain (doubledStep _))

theorem startNear (h : x ≤ᵣ Ratio.one) (k : y ≤ᵣ Ratio.one) :
    Near x (mean y x) zero :=
  ⟨h.chain (Ratio.grow_right _ _),(aboveMean (k.add h)).chain (Ratio.grow_right _ _)⟩

theorem approach (f : Sign → Ratio) (ha : atSign f a ≤ᵣ Ratio.one)
    (hb : atSign f b ≤ᵣ Ratio.one) :
    ∀ n, ∃ t, Later a b t ∧ Near (atSign f b) (atSign f t) n := by
  apply Attach.every
  · exact ⟨bracket a b,.once,startNear hb ha⟩
  rintro n ⟨t,g,k⟩
  exact ⟨bracket t b,.next g,contract k⟩

theorem supports (e : Later a b z) (h : Uses a i ∨ Uses b i) : Uses z i := by
  induction e with
  | once => exact at_bracket.mpr h
  | next _ k => exact .left _ k

theorem notSame (f : Sign → Ratio) (h : ¬(atSign f a ≃ᵣ atSign f b)) :
    ¬Space.Same s a b :=
  fun m => h (invariant f m)

end Line

end Interval

end ReasonProblem.Diagrams.Reflection
