import ReasonProblem.Diagrams.IntervalOrder

/-! An outside pair of opposing instructions keeps the two operands distinct.
The single resulting question reads the comparison of arbitrary finite paths.
This includes the cases of equal inputs and of complementary inputs. -/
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

def test (p q : Path) := F.joint (.left p) (.left q)

def decide (p q : Path) : F.Evidence (F.test p q) (compare p q) :=
  F.readPair (.left p) (.left q)

theorem legalQuestion (p q : Path) : Ask s (F.test p q) F.U F.V :=
  (F.onJoint _ _).ask

variable {F} {r : Row}

theorem singleAnswer {p x y : Sign} {i j : Response}
    (u : answers r p x y i) (v : answers r p x y j) : i = j := by
  cases i <;> cases j
  · exact rfl
  · exact (u.2 v.1).elim
  · exact (u.2 v.2).elim
  · exact (u.2 v.1).elim
  · exact rfl
  · exact (u.2 v.1).elim
  · exact (v.2 u.2).elim
  · exact (v.2 u.1).elim
  exact rfl

theorem pairSame (p q : Path) (e : Space.Same s (F.mark p) (F.mark q)) :
    Space.Same s (F.joint p q) F.M :=
  .chain (.joint e (.self (F.formMark q.mirror))) (Path.reflected F.formA F.formB q)

variable (l : Extends s r F.record)
include l

theorem testBuilt (p q : Path) : Built s (F.test p q) :=
  joinBuilt (F.builtMark (.left p)) (F.builtMark (.right q.mirror))
    (Evidence.apart (F.leftWins p) (F.rightWins q.mirror) l)

theorem result (p q : Path) (t : Response) :
    answers r (F.test p q) F.U F.V t ↔ compare p q = t :=
  ⟨fun g => singleAnswer ((F.decide p q).sound l) g,
    fun e => e ▸ (F.decide p q).sound l⟩

theorem tieTest (p q : Path) :
    answers r (F.test p q) F.U F.V .tie ↔ p = q :=
  (result l p q .tie).trans ⟨equalPaths p q,fun h => h ▸ equalTie p⟩

theorem exactMark (p q : Path) : Space.Same s (F.mark p) (F.mark q) ↔ p = q := by
  refine ⟨fun h => equalPaths p q ?_,fun h => h ▸ .self (F.formMark p)⟩
  exact singleAnswer ((F.readPair p q).sound l)
    (moveAnswer l.1 (pairSame p q h).rev F.formU F.formV l.2.2.2.1)

theorem certified (p q : Path) :
    Built s (F.test p q) ∧ Built s F.U ∧ Built s F.V ∧
    Ask s (F.test p q) F.U F.V ∧ answers r (F.test p q) F.U F.V (compare p q) :=
  ⟨testBuilt l p q,F.builtU,F.builtV,F.legalQuestion p q,(F.decide p q).sound l⟩

end Axis

end Interval

end ReasonProblem.Diagrams.Reflection
