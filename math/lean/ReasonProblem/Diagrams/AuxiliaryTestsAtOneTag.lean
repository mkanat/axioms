import ReasonProblem.Diagrams.GrammarInTheTermModel

/-! To prove a property of one kind of mark, keep the original test and attach the
new property just at that tag. The row for the extra test is supplied by
comprehension. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Henkin.Drawing
open Sign
set_option linter.concreteInstances false

section
open Space
namespace Grammar

open Raw

def PlusTest (t i : Sign) (w : Word) :=
  Mark w ∧ ∀ z : Word, Eqv w (tag t z) → Has i z

variable {t i a : Sign} {x y z : Word}

theorem extra (t i : Sign) : Test (PlusTest t i) := by
  intro C x u
  unfold PlusTest
  apply (check u).and
  apply Definable.allN
  exact (u.moreN.eq ((Named.given (spell t)).pair (.latest _))).imp
    ((Letter.given i).read (.latest _))

theorem spelling (a : Sign) : (spell a : Word) = alphabet.read a := by
  induction a with
  | tip => exact rfl
  | fork _ _ l r => exact congrArg₂ Pattern.pair l r

theorem tagEq (h : Eqv (tag t x) (tag a y)) : t = a := by
  have e : Eqv (spell t) (spell a) := h.parts.1
  rw [spelling,spelling] at e
  exact literalExact.mp ((Eqv.expanded _).trans (e.trans (Eqv.expanded _).symm))

theorem other (h : a ≠ t) (k : Mark (tag a z)) : PlusTest t i (tag a z) :=
  ⟨k,fun _ e => (h (tagEq e)).elim⟩

theorem here (k : Mark (tag t z)) (g : Has i z) : PlusTest t i (tag t z) :=
  ⟨k,fun _ e => (e.parts.2.respects _).mp g⟩

theorem PlusTest.output (h : PlusTest t i (tag t z)) : Has i z := h.2 _ (.self _)

theorem supplement [Cases] (p : RulesFor (PlusTest t i)) (h : Mark (tag t z)) :
    Has i z := (least (extra _ _) p h).output

end Grammar
end

/-! When the tag differs, only the original components are required in the
conclusion. -/
section
open Space
namespace Grammar

variable {t : Sign} (i : Sign)

theorem stocks (h : Ink.name ≠ t) : Stocks (PlusTest t i) :=
  ⟨fun x s => other h (rules.1.1 x s),
    fun j s x k => other h (rules.1.2 j s x k.1)⟩

theorem forms (h : Ink.literal ≠ t) : Forms (PlusTest t i) :=
  ⟨fun s x k => other h (rules.2.1.1 s x k.1),
    fun s x y k l => other h (rules.2.1.2 s x y k.1 l.1)⟩

theorem contributors (h : Ink.pair ≠ t) : Contributors (PlusTest t i) :=
  ⟨fun x => other h (rules.2.2.1.1 x),
    fun x y j k => other h (rules.2.2.1.2.1 x y j k.1),
    fun x y j k => other h (rules.2.2.1.2.2 x y j k.1)⟩

theorem identities (h : Ink.same ≠ t) : Identities (PlusTest t i) :=
  ⟨fun s x k => other h (rules.2.2.2.1.1 s x k.1),
    fun s x y k => other h (rules.2.2.2.1.2.1 s x y k.1),
    fun s x y z k l => other h (rules.2.2.2.1.2.2.1 s x y z k.1 l.1),
    fun s x y a b k l => other h (rules.2.2.2.1.2.2.2 s x y a b k.1 l.1)⟩

theorem exchanges (h : Ink.same ≠ t) : Exchanges (PlusTest t i) :=
  ⟨fun s x y k l => other h (rules.2.2.2.2.1.1 s x y k.1 l.1),
    fun s x y a b k l m n => other h (rules.2.2.2.2.1.2.1 s x y a b k.1 l.1 m.1 n.1),
    fun s x k => other h (rules.2.2.2.2.1.2.2 s x k.1)⟩

theorem moves (h : Ink.asks ≠ t) : Moves (PlusTest t i) :=
  ⟨fun p y => other h (rules.2.2.2.2.2.1 p y),
   fun p y z k => other h (rules.2.2.2.2.2.2 p y z k.1)⟩

theorem laterTag {a b : Sign} (k : a ≠ b) : Ink.more a ≠ Ink.more b :=
  fun h => k (Raw.parts h).2

theorem differentTag {a : Sign} : Ink.name ≠ Ink.more a := Raw.apart _ _

end Grammar
end

end Henkin.Drawing

end ReasonProblem.Diagrams.Reflection
