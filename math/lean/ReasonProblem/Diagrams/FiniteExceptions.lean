import ReasonProblem.Diagrams.ExceptionLists

/-! A finite rule has a default reply and a list of exceptions. Two rules may
agree on all writings even if their texts differ. Equality of all answers is
decidable by finitely many comparisons of texts. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Patterns
open Sign Space Reflection.Interval

structure Rule where
  base : Bool
  changes : Sign

namespace Rule

def text (r : Rule) := fork (if r.base then tip else fork tip tip) r.changes

def normally : Bool → Prop
  | true => True
  | false => False

def Yes (r : Rule) (x : Sign) :=
  match r.base with
  | true => ¬Listed r.changes x
  | false => Listed r.changes x

def reply (r : Rule) (x : Sign) : Decidable (r.Yes x) := by
  cases r with
  | mk b s =>
    cases b with
    | false => exact contains s x
    | true =>
      cases contains s x with
      | isTrue h => exact .isFalse (fun k => k h)
      | isFalse h => exact .isTrue h

def Same (r t : Rule) := ∀ x, r.Yes x ↔ t.Yes x

variable {r t w : Rule} {x : Sign}

theorem self (r : Rule) : r.Same r := fun _ => Iff.rfl
theorem Same.flip (h : r.Same t) : t.Same r := fun x => (h x).symm
theorem Same.link (h : r.Same t) (k : t.Same w) : r.Same w := fun x => (h x).trans (k x)

theorem ordinary (h : ¬Listed r.changes x) : r.Yes x ↔ normally r.base := by
  cases r with
  | mk b s =>
    cases b with
    | false => exact ⟨h,False.elim⟩
    | true => exact ⟨fun _ => trivial,fun _ => h⟩

theorem defaults (h : r.Same t) : r.base = t.base := by
  have m := outside r.changes t.changes
  have e : normally r.base ↔ normally t.base :=
    (ordinary (r := r) m.1).symm.trans ((h _).trans (ordinary (r := t) m.2))
  revert e
  cases r.base <;> cases t.base
  · exact fun _ => rfl
  · exact fun k => (False.elim (k.mpr trivial))
  · exact fun k => (False.elim (k.mp trivial))
  exact fun _ => rfl

theorem changeList (h : r.Same t) : Covered r.changes t.changes := by
  have e := defaults h
  obtain ⟨b,u⟩ := r
  obtain ⟨c,v⟩ := t
  change b = c at e
  cases e
  intro x k
  cases b with
  | false => exact (h _).mp k
  | true =>
    cases contains v x with
    | isTrue z => exact z
    | isFalse z => exact ((h x).mpr z k).elim

theorem exactTest : r.Same t ↔ r.base = t.base ∧
    Covered r.changes t.changes ∧ Covered t.changes r.changes := by
  refine ⟨fun h => ⟨defaults h,changeList h,changeList h.flip⟩,?_⟩
  rintro ⟨e,f,g⟩ x
  obtain ⟨b,u⟩ := r
  obtain ⟨c,v⟩ := t
  change b = c at e
  cases e
  cases b with
  | false => exact ⟨f x,g x⟩
  | true => exact not_congr ⟨f x,g x⟩

def compareAll (r t : Rule) : Decidable (r.Same t) := by
  cases decEq r.base t.base with
  | isFalse h => exact .isFalse (fun k => h (defaults k))
  | isTrue h =>
    cases check r.changes t.changes with
    | isFalse f => exact .isFalse (fun k => f (changeList k))
    | isTrue f =>
      cases check t.changes r.changes with
      | isFalse g => exact .isFalse (fun k => g (changeList k.flip))
      | isTrue g => exact .isTrue (exactTest.mpr ⟨h,f,g⟩)

end Rule

end Patterns

end ReasonProblem.Diagrams.Reflection
