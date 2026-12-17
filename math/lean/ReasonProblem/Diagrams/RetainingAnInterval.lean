import ReasonProblem.Diagrams.FixedEndpoints

/-! Halves, inner halves and outer quarters retain the endpoint
conditions. All later assignments remain admissible. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Interval.Possibility
open Sign Space Line Formation CollectionRatioSyntax

namespace Window
variable {s : Sign} {F : Axis s} {d : Window} {c : Ratio} {b k : Bool}

structure Ready (F : Axis s) (d : Window) : Prop where
  low : Mark F d.lo
  high : Mark F d.hi
  ordered : atSign F.positions d.lo <ᵣ atSign F.positions d.hi

theorem beginAt (F : Axis s) : Ready F (start F) :=
  ⟨(starts F).1,(starts F).2.1,(starts F).2.2⟩

theorem Ready.allowed (h : Ready F d) (m : d.In F c) : Allowed c :=
  Span.allowed h.low.allowed h.high.allowed m

theorem Ready.middle (h : Ready F d) : Mark F d.mid :=
  h.low.join h.high h.ordered

theorem Ready.less (h : Ready F d) : atSign F.positions d.lo <ᵣ atSign F.positions d.mid :=
  (Formation.middle h.ordered).1

theorem Ready.more (h : Ready F d) : atSign F.positions d.mid <ᵣ atSign F.positions d.hi :=
  (Formation.middle h.ordered).2

theorem Ready.half (h : Ready F d) (b : Bool) : Ready F (d.half b) := by
  cases b
  · exact ⟨h.middle,h.high,h.more⟩
  exact ⟨h.low,h.middle,h.less⟩

theorem Ready.inner (h : Ready F d) : Ready F d.inner :=
  ⟨(h.half true).middle,(h.half false).middle,
    (h.half true).more.then_le (h.half false).less.le⟩

theorem Ready.select (h : Ready F d) (b : Bool) : Ready F (d.select b) :=
  (h.half b).inner

theorem Ready.outer (h : Ready F d) (k : Bool) : Ready F (d.outer k) :=
  (h.half k).half k

theorem Ready.advance (h : Ready F d) (b k : Bool) : Ready F (d.advance b k) :=
  (h.select b).outer k

def Side (F : Axis s) (d : Window) (c : Ratio) : Bool → Prop
  | true => c <ᵣ atSign F.positions d.mid
  | false => atSign F.positions d.mid <ᵣ c

theorem Ready.firstSide (h : Ready F d) (m : (d.advance b k).In F c) : Side F d c b := by
  have t := Span.bounds (h.select b).ordered ((outerPart F _ k) _ m)
  cases b
  · exact ((h.half false).half true).less.then_le t.1
  exact t.2.then_lt ((h.half true).half false).more

theorem Ready.nextSide (h : Ready F d) (m : (d.outer k).In F c) : Side F d c k := by
  have t := Span.bounds (h.outer k).ordered m
  cases k
  · exact (h.half false).less.then_le t.1
  exact t.2.then_lt (h.half true).more

end Window

end Interval.Possibility

end ReasonProblem.Diagrams.Reflection
