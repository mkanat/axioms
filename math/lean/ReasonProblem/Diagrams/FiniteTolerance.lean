import ReasonProblem.Diagrams.LineAgreement

/-! One finite precision suffices to preserve a given strict comparison when
either alternative moves. The bounds are computed entirely on numeral writings.
-/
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
variable {x y z u v p : Ratio} {n m : Count}

def Near (x y : Ratio) (n : Count) := x ≤ᵣ y +ᵣ Ratio.eps n ∧ y ≤ᵣ x +ᵣ Ratio.eps n

theorem Near.flip (h : Near x y n) : Near y x n := ⟨h.2,h.1⟩

theorem Near.relax (h : Near x y n) (l : m ≤ₙ n) : Near x y m :=
  ⟨h.1.chain ((Ratio.refl _).add (Ratio.smaller l)),
    h.2.chain ((Ratio.refl _).add (Ratio.smaller l))⟩

theorem Near.left (h : Near x y n) (u : Ratio) : Near (u +ᵣ x) (u +ᵣ y) n :=
  ⟨((Ratio.refl _).add h.1).chain (Ratio.assoc_add _ _ _).2,
    ((Ratio.refl _).add h.2).chain (Ratio.assoc_add _ _ _).2⟩

theorem Near.right (h : Near x y n) (u : Ratio) : Near (x +ᵣ u) (y +ᵣ u) n :=
  ⟨(Ratio.flip_add _ _).1.chain ((h.left u).1.chain
      ((Ratio.flip_add _ _).1.add (Ratio.refl _))),
    (Ratio.flip_add _ _).1.chain ((h.left u).2.chain
      ((Ratio.flip_add _ _).1.add (Ratio.refl _)))⟩

theorem afterGap (e : x <ᵣ y) (k : Near y z (Ratio.between x y)) : x <ᵣ z :=
  Ratio.Lt.of_not_le fun t => (Ratio.gap e).not_le (k.1.chain (t.add (Ratio.refl _)))

theorem beforeGap (e : x <ᵣ y) (k : Near x z (Ratio.between x y)) : z <ᵣ y :=
  k.2.then_lt (Ratio.gap e)

theorem Favors.robust (h : Favors p x y) :
    ∃ n, (∀ z, Near x z n → Favors p z y) ∧ ∀ z, Near y z n → Favors p x z := by
  rcases h with ⟨d,k⟩|⟨d,k⟩
  · let a := Ratio.between x y
    let b := Ratio.between (p +ᵣ p) (x +ᵣ y)
    exact ⟨plus a b,
      fun z e => .inl ⟨beforeGap d (e.relax (le_sum _ _)),
        afterGap k ((e.relax (le_sum_right _ _)).right y)⟩,
      fun z e => .inl ⟨afterGap d (e.relax (le_sum _ _)),
        afterGap k ((e.relax (le_sum_right _ _)).left x)⟩⟩
  let a := Ratio.between y x
  let b := Ratio.between (x +ᵣ y) (p +ᵣ p)
  exact ⟨plus a b,
    fun z e => .inr ⟨afterGap d (e.relax (le_sum _ _)),
      beforeGap k ((e.relax (le_sum_right _ _)).right y)⟩,
    fun z e => .inr ⟨beforeGap d (e.relax (le_sum _ _)),
      beforeGap k ((e.relax (le_sum_right _ _)).left x)⟩⟩

end Line

end Interval

end ReasonProblem.Diagrams.Reflection
