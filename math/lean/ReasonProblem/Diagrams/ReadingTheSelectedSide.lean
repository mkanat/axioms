import ReasonProblem.Diagrams.RetainingAnInterval

/-! The query always has three distinct representatives. Its answer is
strict on the interval retained after either of our two decisions. -/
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

theorem Ready.ask (h : Ready F d) : Ask s F.A F.C d.mid := by
  obtain ⟨ab,ac,bc⟩ := F.distinct
  have z := h.middle
  exact ⟨F.formA,F.formC,z.formed,fun e => ac e.individuals,
    fun e => ab (at_point.mp ((e.preserves _).mpr z.uses)).symm,
    fun e => bc (at_point.mp ((e.preserves _).mpr z.uses)),
    _,_,_,.one _,.one _,z.uses,ac,ab,bc.symm⟩

def Reply (F : Axis s) (d : Window) (r : Row) : Bool → Prop
  | true => Strict r F.A F.C d.mid
  | false => Strict r F.A d.mid F.C

theorem Ready.reply (h : Ready F d) (l : Allowed c) (k : Side F d c b) :
    Reply F d (reading s (put F c)) b := by
  have a : atSign (put F c) F.A = Ratio.none := atA F c
  have t : atSign (put F c) F.C = c := atC F c
  have m : atSign (put F c) d.mid = atSign F.positions d.mid := h.middle.constant c
  cases b
  · apply (Line.strict _).mpr
    refine ⟨h.ask.reverse,?_⟩
    rw [a,t,m]
    exact nearEnd (lowAbove.then_le h.middle.allowed.1) k
  apply (Line.strict _).mpr
  refine ⟨h.ask,?_⟩
  rw [a,t,m]
  exact nearEnd (lowAbove.then_le l.1) k

theorem Ready.both (h : Ready F d) (p : (d.advance b k).In F c) :
    Reply F d (reading s (put F c)) b ∧ Reply F (d.select b) (reading s (put F c)) k :=
  have t := (h.advance b k).allowed p
  ⟨h.reply t (h.firstSide p),(h.select b).reply t ((h.select b).nextSide p)⟩

end Window

end Interval.Possibility

end ReasonProblem.Diagrams.Reflection
