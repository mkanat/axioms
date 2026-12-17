import ReasonProblem.Diagrams.ThreePointTest

/-! On a positively oriented interval each word gives a strictly interior
position. The side of the first difference orders the positions, with the empty
continuation between left and right. -/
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

variable {a b x y : Ratio}

def position (a b : Ratio) : Path → Ratio
  | .center => mean a b
  | .left p => mean a (position a b p)
  | .right p => mean b (position a b p)

theorem location (f : Sign → Ratio) (u v : Sign) (p : Path) :
    atSign f (Path.placeAt u v p) = position (atSign f u) (atSign f v) p := by
  induction p with
  | center => rfl
  | left _ k | right _ k => exact congrArg₂ mean rfl k

theorem interior (h : a <ᵣ b) (p : Path) : a <ᵣ position a b p ∧ position a b p <ᵣ b := by
  induction p with
  | center => exact middle h
  | left _ k => exact ⟨(middle k.1).1,(middle k.1).2.then_le k.2.le⟩
  | right _ k =>
    exact ⟨k.1.le.then_lt ((middle k.2).1.then_le (swap _ _).1),
      (swap _ _).1.then_lt (middle k.2).2⟩

theorem liftLt (a : Ratio) (h : x <ᵣ y) : mean a x <ᵣ mean a y :=
  Ratio.Lt.of_not_le fun g => h.not_le (sum_iff.mp g).remove_left

theorem lower (h : a <ᵣ b) (p : Path) : position a b (.left p) <ᵣ position a b .center :=
  liftLt a (interior h p).2

theorem higher (h : a <ᵣ b) (p : Path) : position a b .center <ᵣ position a b (.right p) :=
  (swap a b).1.then_lt (liftLt b (interior h p).1)

def Ordered (x y : Ratio) : Response → Prop
  | .left => x <ᵣ y
  | .right => y <ᵣ x
  | .tie => x ≃ᵣ y

theorem liftOrder (a : Ratio) {t : Response} (h : Ordered x y t) :
    Ordered (mean a x) (mean a y) t := by
  cases t with
  | left | right => exact liftLt a h
  | tie => exact Formation.combine (Ratio.same _) h

theorem pathOrder (h : a <ᵣ b) (p q : Path) :
    Ordered (position a b p) (position a b q) (Axis.compare p q) := by
  induction p generalizing q with
  | center =>
    cases q with
    | center => exact Ratio.same _
    | left q => exact lower h q
    | right q => exact higher h q
  | left p k =>
    cases q with
    | center => exact lower h p
    | left q => exact liftOrder a (k q)
    | right q => exact (lower h p).then_le (higher h q).le
  | right p k =>
    cases q with
    | center => exact higher h p
    | left q => exact (lower h q).then_le (higher h p).le
    | right q => exact liftOrder b (k q)

end Line

end Interval

end ReasonProblem.Diagrams.Reflection
