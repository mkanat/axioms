import ReasonProblem.Diagrams.TermEquality

/-! Predicate induction and comprehension for every fixed two-sorted formula
hold in the constructed model. Both are read directly from proofs in the
stronger book. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Henkin
open Sign

open FiniteProof

theorem asWritten (p : Line) : subF atom id p = p :=
  unambiguous (congrArg Sign.label (writeRename (f := id) (g := id) (b := id) (w := id)
    (a := id) (v := id) (fun _ => rfl) (fun _ => rfl) p))

theorem atLetters (em : Space.ClassicalCases) (p : Line) :
    Accept p ↔ Means p atom id := by
  have h := truth em p atom id
  rw [asWritten] at h
  exact h

def test (i : Sign) : Line :=
  .imp (.bit i (.lit tip))
    (.imp (.allN (.allN (.imp (.bit i (.var (some none))) (.imp (.bit i (.var none))
      (.bit i (.pair (.var (some none)) (.var none))))))) (.allN (.bit i (.var none))))

theorem testTheorem (i : Sign) : Theorem (test i) := fun _ v => ProofOf.strong.1 (v i)

theorem induct (em : Space.ClassicalCases) (i : Sign)
    (a : Has i (.lit tip)) (j : ∀ x y, Has i x → Has i y → Has i (.pair x y)) :
    ∀ x, Has i x :=
  (atLetters em (test i)).mp (.theoremOf (testTheorem i)) a j

def negF {N V : Type} (p : Sentence N V) : Sentence N V := .imp p .absurd
def iffF {N V : Type} (p q : Sentence N V) : Sentence N V := .and (.imp p q) (.imp q p)
def matrix (p : Sentence (Option Sign) Sign) : Sentence (Option Sign) (Option Sign) :=
  subF atom some p

def capture (p : Sentence (Option Sign) Sign) : Line :=
  negF (.allP (negF (.allN (iffF (.bit none (.var none)) (matrix p)))))

theorem shiftPredicates (p : Sentence (Option Sign) Sign) (n v : Sign → Sign) :
    Raw.Change Raw.keep Raw.skip (p.write (Ink.push n) v)
      ((matrix p).write (Ink.push n) (Ink.push v)) :=
  substituteFormula (σ := atom) (f := some)
    (fun _ => Raw.Check.sameN _) (fun _ => Raw.Check.skipP _) p

theorem captureTheorem (p : Sentence (Option Sign) Sign) : Theorem (capture p) :=
  fun n v => ProofOf.strong.2.1 _ _ (Raw.expand (shiftPredicates p n v))

theorem skipAt (p : Sentence (Option Sign) Sign) (x : Word) (i : Sign) :
    subF (plug x) (place id i) (matrix p) = putN p x :=
  (subF_twice _ _ _ _ _).trans (subF_eq (fun _ => rfl) (fun _ => rfl) _)

variable (em : Space.ClassicalCases)
include em

theorem comprehend (p : Sentence (Option Sign) Sign) :
    ∃ i, ∀ x, Has i x ↔ Accept (putN p x) := by
  have g := (atLetters em _).mp (Accept.theoremOf (captureTheorem p))
  rcases em (∃ i, ∀ x, Has i x ↔ Accept (putN p x)) with h|h
  · exact h
  apply False.elim
  apply g
  intro i u
  apply h
  refine ⟨i,fun x => ?_⟩
  have k := truth em (matrix p) (plug x) (place id i)
  rw [skipAt] at k
  exact Iff.trans ⟨(u x).1,(u x).2⟩ k.symm

theorem comprehension {N V : Type} (p : Sentence (Option N) V) (ρ : N → Word) (δ : V → Sign) :
    ∃ i, ∀ x, Has i x ↔ Means p (place ρ x) δ := by
  obtain ⟨i,h⟩ := comprehend em (subF (under ρ) δ p)
  refine ⟨i,fun x => (h x).trans ?_⟩
  rw [pluggedN]
  exact truth em _ _ _

end Henkin

end ReasonProblem.Diagrams.Reflection
