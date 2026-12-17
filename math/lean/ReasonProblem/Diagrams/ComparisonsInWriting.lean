import ReasonProblem.Diagrams.UnreadIntervals

/-! Closed formulas in the two-sorted language for both tests. The explicit
classical parameter is only for the reading of the negative existential
abbreviations in the previously written laws. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Interval
open Sign Space

namespace Axis

variable {s : Sign} (F : Axis s)

def conditional (p q : Path) (t : Response) : Saying Empty Empty :=
  forces (.lit s) F.record (decision none (.lit (F.test p q)) (.lit F.U) (.lit F.V) t)

def withoutRecord (p q : Path) (t : Response) : Saying Empty Empty :=
  necessary (.lit s) (decision none (.lit F.fixed) (.lit (F.firstAt p)) (.lit (F.secondAt q)) t)

variable (em : ClassicalCases)
include em

theorem conditionalIff (p q : Path) (t : Response) :
    sat Empty.elim Empty.elim (F.conditional p q t) ↔ compare p q = t := by
  apply (forcesAt _ _ em _ _ _).trans
  change ((∃ u, Extends (signs.read s) u _) ∧ ∀ u, Extends (signs.read s) u _ → _) ↔ _
  rw [self_read]
  constructor
  · intro k
    exact (result F.consistent _ _ _).mp ((decisionAt _ _ none _ _ _ _).mp (k.2 _ F.consistent))
  exact fun h => ⟨⟨_,F.consistent⟩,fun u l =>
    (decisionAt _ _ none _ _ _ _).mpr ((result l p q t).mpr h)⟩

theorem withoutRecordIff (p q : Path) (t : Response) :
    sat Empty.elim Empty.elim (F.withoutRecord p q t) ↔ p = q ∧ t = .tie := by
  apply (necessaryAt _ _ em _ _).trans
  change (∀ u, Lawful (signs.read s) u → _) ↔ _
  rw [self_read]
  apply Iff.trans _ (F.classified p q t)
  exact forall_congr' fun r => imp_congr Iff.rfl (decisionAt _ _ none _ _ _ _)

end Axis

end Interval

end ReasonProblem.Diagrams.Reflection
