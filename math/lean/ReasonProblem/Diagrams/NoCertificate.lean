import ReasonProblem.Diagrams.Pullback

/-! A statement of the obstruction for theorems of the concrete proof book,
using its actual derivations. The carrier in the proposed interpretation may
have a different equality from that of the term model. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Henkin
open Sign

open Raw

def Omission :=
  ∃ (H : Type) (B : Alphabet H) (W : H → Prop) (A : Atlas B W),
    A.Visible ∧ Closed B calculus W ∧ ¬W (B.read (atSelf calculus))

theorem noOmission (em : Space.ClassicalCases) : ¬Omission := by
  rintro ⟨_,_,_,_,g,k,h⟩
  exact Atlas.obstruction em g k h

theorem noCertificate (em : Space.ClassicalCases) (p : Sentence Empty Empty)
    (h : Means p Empty.elim Empty.elim → Omission) :
    ¬Written calculus (proved (p.write Empty.elim Empty.elim)) :=
  fun d => noOmission em (h (sound em d))

theorem noOrdinaryInspection (em : Space.ClassicalCases) {A : Atlas signs (Written calculus)} :
    ¬A.Visible := by
  intro g
  apply noOmission em
  refine ⟨_,_,_,A,g,written_closed _,?_⟩
  rw [self_read]
  exact no_proof

theorem literalExact {s t : Sign} : Eqv (.lit s) (.lit t) ↔ s = t := by
  refine ⟨?_,fun h => h ▸ Eqv.self _⟩
  induction s generalizing t with
  | tip =>
    cases t with
    | tip => exact fun _ => rfl
    | fork l r => exact fun h => (Eqv.separate _ _ ((h.trans (.literal l r)).symm)).elim
  | fork a b l r =>
    cases t with
    | tip => exact fun h => (Eqv.separate _ _ ((Eqv.literal a b).symm.trans h)).elim
    | fork c d =>
      intro h
      have k := ((Eqv.literal a b).symm.trans (h.trans (.literal c d))).parts
      exact congrArg₂ fork (l k.1) (r k.2)

def diagonalRow (x : Word) := ∃ i, Eqv x (.lit i) ∧ ¬Has i x

theorem diagonalAt (i : Sign) : diagonalRow (.lit i) ↔ ¬Has i (.lit i) := by
  refine ⟨?_,fun h => ⟨i,.self _,h⟩⟩
  rintro ⟨j,k,t⟩
  cases literalExact.mp k
  exact t

theorem rowMissing : ¬∃ i, ∀ x, Has i x ↔ diagonalRow x := by
  rintro ⟨i,k⟩
  have h := (k (.lit i)).trans (diagonalAt i)
  have n := fun t => h.mp t t
  exact n (h.mpr n)

theorem notDefinable (em : Space.ClassicalCases) : ¬FormulaOn diagonalRow :=
  fun h => rowMissing (h.realizes em)

end Henkin

end ReasonProblem.Diagrams.Reflection
