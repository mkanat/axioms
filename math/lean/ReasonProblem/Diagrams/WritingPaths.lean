import ReasonProblem.Diagrams.ComparisonsInWriting

/-! A blank takes one left instruction. A bracket takes one right instruction,
then both of its contents. Reading either code from the beginning uniquely
determines both the writing and the remaining instructions. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Patterns
open Sign Space Reflection.Interval

def prepend : Sign → Path → Path
  | tip, v => .left v
  | fork a b, v => .right (prepend a (prepend b v))

def word (x : Sign) := prepend x .center

namespace Initial

def left : Path → Prop
  | .left _ => True
  | .center | .right _ => False

def tail : Path → Path
  | .center => .center
  | .left p | .right p => p

theorem apart (p q : Path) : Path.left p ≠ Path.right q :=
  fun h => (congrArg left h).mp trivial

theorem unique {x y : Sign} {a b : Path} (e : prepend x a = prepend y b) :
    x = y ∧ a = b := by
  induction x generalizing y a b with
  | tip =>
    cases y with
    | tip => exact ⟨rfl,congrArg tail e⟩
    | fork => exact (apart _ _ e).elim
  | fork u v l r =>
    cases y with
    | tip => exact (apart _ _ e.symm).elim
    | fork w z =>
      have h := l (y := w) (a := prepend v a) (b := prepend z b) (congrArg tail e)
      have k := r h.2
      exact ⟨congrArg₂ fork h.1 k.1,k.2⟩

end Initial

theorem exactWord {x y : Sign} : word x = word y ↔ x = y :=
  ⟨fun e => (Initial.unique e).1,congrArg word⟩

def order (x y : Sign) := Axis.compare (word x) (word y)

theorem tied (x y : Sign) : order x y = .tie ↔ x = y :=
  ⟨fun e => exactWord.mp (Axis.equalPaths _ _ e),fun h => h ▸ Axis.equalTie (word x)⟩

def isEqual (x y : Sign) : Decidable (x = y) := by
  cases e : order x y with
  | left | right =>
    exact .isFalse fun d => (congrArg Axis.isTie (e.symm.trans ((tied x y).mpr d))).mpr trivial
  | tie => exact .isTrue ((tied x y).mp e)

variable {s : Sign} {F : Axis s} {r : Row}

def evidence (F : Axis s) (x y : Sign) :
    F.Evidence (F.test (word x) (word y)) (order x y) := F.decide _ _

theorem asks (h : Extends s r F.record) (x y : Sign) :
    let t := F.test (word x) (word y)
    Built s t ∧ Ask s t F.U F.V ∧ answers r t F.U F.V (order x y) ∧
      (answers r t F.U F.V .tie ↔ x = y) :=
  ⟨Axis.testBuilt h _ _,F.legalQuestion _ _,(evidence F x y).sound h,
    (Axis.tieTest h _ _).trans exactWord⟩

end Patterns

end ReasonProblem.Diagrams.Reflection
