import ReasonProblem.Diagrams.AvailableStops

/-! The three decisions that read the order of paths admit a single lawful
completion. This gives the nonvacuous comparison result for every choice of the
three labels. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Interval
open Sign Space

namespace Axis

open Line CollectionRatioSyntax Formation
variable {s : Sign} (F : Axis s)

def positions := stops F.a.val F.b.val F.c.val
def replies := reading s F.positions

theorem consistent : Extends s F.replies F.record := by
  have g : Placement s F.positions := (reserved F.a.val F.b.val F.c.val).1.placed s
  have k := atStops F.distinct
  have h : atSign F.positions F.A = Ratio.none := k.1
  have j : atSign F.positions F.B = Ratio.one := k.2.1
  have t : atSign F.positions F.C = middleMark := k.2.2
  have a : atSign F.positions F.U = lowMark := congrArg₂ mean h t
  have b : atSign F.positions F.V = highMark := congrArg₂ mean j t
  have m : atSign F.positions F.M = middleMark := congrArg₂ mean h j
  have l := lowBelow.then_le highAbove.le
  refine ⟨lawful g,(Line.strict _).mpr ⟨F.onA.ask,?_⟩,
    (Line.strict _).mpr ⟨F.onB.ask.reverse,?_⟩,
    ⟨⟨F.onM.ask,?_⟩,⟨F.onM.ask.reverse,?_⟩⟩,trivial⟩
  · rw [h,a,b]
    exact nearEnd lowAbove l
  · rw [j,b,a]
    exact farEnd highBelow l
  · rw [m,a,b]
    exact (Line.congruent evenStops (Ratio.same _) (Ratio.same _)).mp (Line.center _ _)
  rw [m,b,a]
  exact (Line.congruent ((swap _ _).link evenStops) (Ratio.same _) (Ratio.same _)).mp
    (Line.center _ _)

theorem identity (p q : Path) : Space.Same s (F.mark p) (F.mark q) ↔ p = q :=
  exactMark F.consistent p q

theorem realizesAll :
    ∃ r, Extends s r F.record ∧ ∀ p q, Built s (F.test p q) ∧
      Ask s (F.test p q) F.U F.V ∧ (answers r (F.test p q) F.U F.V .tie ↔ p = q) :=
  ⟨F.replies,F.consistent,fun p q =>
    ⟨testBuilt F.consistent p q,F.legalQuestion p q,tieTest F.consistent p q⟩⟩

end Axis

end Interval

end ReasonProblem.Diagrams.Reflection
