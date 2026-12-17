import ReasonProblem.Diagrams.TheoryPrinciples

/-! Every one of its rows closed under the proof rules must contain the
diagonal mark. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Henkin
open Sign

open FiniteProof
variable {N V : Type}

theorem valueAt (t : Pattern N) (ρ : N → Word) :
    Eqv (replace ρ t) (t.value alphabet ρ) := by
  induction t with
  | var => exact .self _
  | lit s => exact .expanded s
  | pair _ _ l r => exact l.pair r

theorem closedTest (r : Rules N) (ρ : N → Word) (δ : V → Sign) (i : V) :
    Means (r.say i) ρ δ ↔ r.test alphabet (Has (δ i)) ρ := by
  induction r with
  | mark t => exact (valueAt t ρ).respects _
  | given t _ h => exact imp_congr ((valueAt t ρ).respects _) (h _)
  | both _ _ l r => exact and_congr (l _) (r _)
  | every _ h => exact forall_congr' fun _ => h _

theorem readsQuestion (r : Book) (x : Word) :
    Means (question r) (place Empty.elim x) Empty.elim ↔
    ¬∀ i, Closed alphabet r (Has i) → Has i (claim alphabet x x) := by
  have u (i : Sign) := (closedTest (r.change some) (place Empty.elim x)
    (place Empty.elim i) none).trans (r.changed (ρ := Empty.elim) alphabet (Has i) (fun j => j.elim))
  have v (i : Sign) := (valueAt Reflection.self (place Empty.elim x)).respects i
  exact not_congr (forall_congr' fun i => imp_congr (u i) (v i))

variable (em : Space.ClassicalCases)
include em

theorem answerFalse : ¬Means (question Raw.calculus) (place Empty.elim (.var tip)) Empty.elim := by
  intro h
  have k := (truth em _ _ _).mpr h
  exact Accept.contra (p := claimAt) ((Accept.implication em).mpr (fun _ => k)) Accept.start

theorem atInput : Eqv (.var tip) (.lit Raw.diagonalInput) := by
  rcases Accept.complete em (.eq (.var tip) (.lit Raw.diagonalInput)) with t|t
  · exact t
  apply False.elim
  apply Accept.contra (p := claimAt) _ Accept.start
  apply (Accept.implication em).mpr
  exact fun h => (h.contra t).elim

theorem modelMark (i : Sign) (c : Closed alphabet Raw.calculus (Has i)) :
    Has i (alphabet.read (atSelf Raw.calculus)) := by
  have x := (atInput em).trans (Eqv.expanded _)
  have k := (not_congr (readsQuestion Raw.calculus (.var tip))).mp (answerFalse em)
  have u : ∀ j, Closed alphabet Raw.calculus (Has j) → Has j (claim alphabet (.var tip) (.var tip)) :=
    (em _).elim id (fun h => (k h).elim)
  exact ((Eqv.pair (Eqv.self _) (x.pair x)).respects i).mp (u i c)

theorem noInspection :
    ¬∃ i, Closed alphabet Raw.calculus (Has i) ∧ ¬Has i (alphabet.read (atSelf Raw.calculus)) :=
  fun ⟨i,h,k⟩ => k (modelMark em i h)

end Henkin

end ReasonProblem.Diagrams.Reflection
