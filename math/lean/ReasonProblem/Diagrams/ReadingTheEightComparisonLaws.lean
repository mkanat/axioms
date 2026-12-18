import ReasonProblem.Diagrams.InterpretingAQuestion

/-! Apply the domain, totality, congruence and transitivity arguments directly to
the four sentences of the theory. -/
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
namespace Reading
open Space Answers
open FiniteProof (replace)
open Reflection.Change.Specification (upAt existsRow)
variable {N V : Type} (ρ : N → Word) (δ : V → Sign)

variable [Cases] {s : Word} {r f : Sign} (e : Labels.Numbering s f) (h : Reports s f r)
include e h

omit e in
theorem domain : AtInput s r (Space.domain newVar none) := by
  intro p x y k
  apply (asked _ _ _ _ _ _).mpr
  exact h.asked k

theorem total : AtInput s r (Space.total newVar none) := by
  intro p x y w u
  exact (Answers.total e h (p := p) (x := x) (y := y)
    ((asked _ _ _ _ _ _).mp w)).resolve_left u

theorem same : AtInput s r (Space.congruent newVar none) := by
  intro p x y q a b l m n
  have i : Grammar.Same s p q := (Grammar.tests _ _ _).mp l
  have j : Grammar.Same s x a := (Grammar.tests _ _ _).mp m
  have k : Grammar.Same s y b := (Grammar.tests _ _ _).mp n
  exact ⟨carry e h i j k,carry e h i.symm j.symm k.symm⟩

omit e in
theorem transitive : AtInput s r (Space.transitivity newVar none) := by
  intro p x y z l m w
  exact Answers.transitive h (p := p) (x := x) (y := y) (z := z) l m ((asked _ _ _ _ _ _).mp w)

end Reading
end

/-! Supply witnesses to the written existential tests for Separation and Stability.
Agreement holds even when the two subjects have the same description. -/
section
namespace Reading
open Space Answers
open FiniteProof (replace)
open Reflection.Change.Specification (upAt existsRow)
variable {N V : Type} (ρ : N → Word) (δ : V → Sign)

variable [Cases] {s : Word} {r f : Sign} (e : Labels.Numbering s f) (h : Reports s f r)
include e h

omit e in
theorem agreement : AtInput s r (Space.agreement newVar none) := by
  intro p q x y _ a b c
  exact Answers.agreement h (p := p) (q := q) (x := x) (y := y) a b ((asked _ _ _ _ _ _).mp c)

theorem separate : AtInput s r (Space.separation newVar none) := by
  intro i j k a b c d
  apply (tells _ _ _ _ _ _).mpr
  exact Answers.separate e h (i := i) (j := j) (k := k)
    ((Grammar.tests _ _ _).mp a) ((Grammar.tests _ _ _).mp b) ((Grammar.tests _ _ _).mp c) d

theorem balance : AtInput s r (Space.balance newVar none) := by
  intro x y
  have t := Answers.balance e h x y
  constructor
  · exact fun a => t.1 ((asked _ _ _ _ _ _).mp a)
  exact fun a d => t.2 ((asked _ _ _ _ _ _).mp a) ((tells _ _ _ _ _ _).mp d)

theorem stable : AtInput s r (Space.stability newVar none) := by
  intro p x y k
  obtain ⟨z,l,m,n⟩ := Answers.stable e h (p := p) (x := x) (y := y) k
  apply (someAt _ _ _).mpr
  refine ⟨z,?_,?_,n⟩
  · apply (Grammar.tests _ _ _).mpr
    exact l
  apply (asked _ _ _ _ _ _).mpr
  exact m

theorem laws : AtInput s r (Space.laws newVar none) :=
  ⟨domain h,total e h,same e h,transitive h,agreement h,separate e h,balance e h,stable e h⟩

end Reading
end

/-! Read the actual existential sentence for a lawful row. It holds even when the
stock is a general element of the model. -/
section
def everyStock : Sentence Empty Empty := .allN (Space.completion Space.newVar)

theorem completed (em : Space.ClassicalCases) : Means everyStock Empty.elim Empty.elim := by
  let _ : Cases := ⟨em⟩
  intro s
  obtain ⟨f,e⟩ := Labels.available s
  obtain ⟨r,h⟩ := Answers.reports s f
  exact (Reflection.Change.Specification.existsRow _ _ em _).mpr ⟨r,Reading.laws e h⟩
end

end Henkin.Drawing

end ReasonProblem.Diagrams.Reflection
