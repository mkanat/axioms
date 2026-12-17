import ReasonProblem.Diagrams.PlacingLabels

/-! Five reserved locations obtained by bisection. Any other labels keep their
assigned positions. Three actual points suffice for the interval comparison. -/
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

def middleMark := mean Ratio.none Ratio.one
def lowMark := mean Ratio.none middleMark
def highMark := mean Ratio.one middleMark

theorem midAbove : Ratio.none <ᵣ middleMark := (middle Ratio.one_pos).1
theorem midBelow : middleMark <ᵣ Ratio.one := (middle Ratio.one_pos).2
theorem lowAbove : Ratio.none <ᵣ lowMark := (middle midAbove).1
theorem lowBelow : lowMark <ᵣ middleMark := (middle midAbove).2
theorem highAbove : middleMark <ᵣ highMark :=
  (middle midBelow).1.then_le (swap _ _).2
theorem highBelow : highMark <ᵣ Ratio.one :=
  (swap _ _).1.then_lt (middle midBelow).2

theorem evenStops : mean lowMark highMark ≃ᵣ middleMark :=
  (Formation.exchange Ratio.none middleMark Ratio.one middleMark).link
    ((Formation.combine (Ratio.same middleMark) (unchanged _)).link (unchanged middleMark))

def stops (a b c : Sign) :=
  assign (assign (assign (below lowMark) a Ratio.none) b Ratio.one) c middleMark

theorem reserved (a b c : Sign) :
    Supplies (stops a b c) ∧ Free (stops a b c) lowMark ∧ Free (stops a b c) highMark := by
  have room {z : Ratio} (l : lowMark ≤ᵣ z) :=
    (aboveFree lowAbove l).after (fun t => (lowAbove.then_le l).not_le t.2) a
  have m := lowBelow.le.chain midBelow.le
  have n := lowBelow.le.chain highAbove.le
  have r := (belowSupplies lowMark).after (zeroFree _) Ratio.one_pos.le a
  have t := r.after (room m) (Ratio.refl _) b
  have mid := (room lowBelow.le).after (fun k => midBelow.not_le k.1) b
  have low := (room (Ratio.refl _)).after
    (fun k => (lowBelow.then_le midBelow.le).not_le k.1) b
  have high := (room n).after (fun k => highBelow.not_le k.1) b
  exact ⟨t.after mid midBelow.le c,low.after (fun k => lowBelow.not_le k.1) c,
    high.after (fun k => highAbove.not_le k.2) c⟩

theorem atStops {a b c : Sign} (d : Different a b c) :
    stops a b c a = Ratio.none ∧ stops a b c b = Ratio.one ∧ stops a b c c = middleMark := by
  unfold stops
  rw [atOther _ _ d.2.1,atOther _ _ d.2.2,atOther _ _ d.1,atAssigned,atAssigned,atAssigned]
  exact ⟨rfl,rfl,rfl⟩

def five (a b c u v : Sign) := assign (assign (stops a b c) u lowMark) v highMark

theorem fiveSupply (a b c u v : Sign) : Supplies (five a b c u v) := by
  obtain ⟨f,l,r⟩ := reserved a b c
  have k := r.after (fun t => (lowBelow.then_le highAbove.le).not_le t.2) u
  exact (f.after l (lowBelow.le.chain midBelow.le) u).after k highBelow.le v

end Line

end Interval

end ReasonProblem.Diagrams.Reflection
