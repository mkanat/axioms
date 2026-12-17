import ReasonProblem.Diagrams.SeveralComparisons

/-! Use one slot for each available variable. Read the nearest slot at the
blank. An outside wrapper passes over the nearest slot. There are no numerical
indices. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace SetProof.Check
open Sign Henkin

variable {V : Type}

def notationAt : {V : Type} → Block V → V → Sign
  | _,.nil,i => i.elim
  | _,.more s,i => Ink.push (notationAt s) i

theorem separate (s : Block V) : Separate (notationAt s) := by
  induction s with
  | nil => exact fun i => i.elim
  | more _ k => exact deeper k

def slot : {V : Type} → Block V → Sign → Option V
  | _,.nil,_ => none
  | _,.more _,tip => some none
  | _,.more s,fork tip t => (slot s t).map some
  | _,.more _,fork (fork _ _) _ => none

theorem atVariable (s : Block V) (i : V) : slot s (notationAt s i) = some i := by
  induction s with
  | nil => exact i.elim
  | more s k =>
    cases i with
    | none => rfl
    | some i =>
      change (slot s (notationAt s i)).map some = _
      rw [k]
      rfl

def text (s : Block V) (p : Formula V) := Approximation.code p (notationAt s)

def equal (s : Block V) (p q : Formula V) : Decidable (p = q) :=
  match Patterns.isEqual (text s p) (text s q) with
  | .isTrue e => .isTrue (Approximation.distinct (separate s) p q e)
  | .isFalse h => .isFalse (fun e => h (congrArg (text s) e))

theorem byQuestion {u : Sign} {F : Interval.Axis u} {r : Space.Row}
    (g : Space.Extends u r F.record) (s : Block V) (p q : Formula V) :
    let t := F.test (Patterns.word (text s p)) (Patterns.word (text s q))
    Space.Built u t ∧ Space.Ask u t F.U F.V ∧ (Space.answers r t F.U F.V .tie ↔ p = q) := by
  obtain ⟨a,h,_,k⟩ := Patterns.asks g (text s p) (text s q)
  exact ⟨a,h,k.trans ⟨Approximation.distinct (separate s) _ _,congrArg (text s)⟩⟩

end SetProof.Check

end ReasonProblem.Diagrams.Reflection
