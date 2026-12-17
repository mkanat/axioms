import ReasonProblem.Diagrams.FiniteOmission

/-! One conjunction defeats all candidates by predicate names and all
finite-tuple interpretations, even when the shape, three formulas and parameter
values can all vary with the conjunction. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Approximation
open Henkin SetProof Target Coding Sign

open FiniteProof

def NoCandidate (p : Formula Empty) :=
  ∀ B : Candidate, B.Names → B.Substitution → ¬B.Tests p

def NoReading (p : Formula Empty) :=
  ∀ (I J A B : Type) (F : Interpretation I J A B) (η : Values A B),
    (F.candidate η).Substitution → ¬(F.candidate η).Tests p

def withBasics (p : Formula Empty) :=
  Formula.and SetLanguage.extensionality (.and SetLanguage.emptySet p)

theorem candidates (em : Space.ClassicalCases) :
    ∃ p, Part Tested p ∧ NoCandidate (withBasics p) := by
  obtain ⟨p,k,h⟩ := finite em
  refine ⟨p,k,?_⟩
  intro B N s t
  have f : B.Sound := ⟨s,t.1⟩
  have u := (Candidate.tested f SetLanguage.emptySet).mp t.2.1
  obtain ⟨x,_⟩ := u
  obtain ⟨i,r⟩ := (N.chart f).cover x
  exact h _ (Chart.present r em) ((Candidate.tested f p).mp t.2.2)

theorem readings (em : Space.ClassicalCases) :
    ∃ p, Part Tested p ∧ NoCandidate p ∧ NoReading p := by
  obtain ⟨p,k,h⟩ := candidates em
  refine ⟨withBasics p,.together (.one .ext) (.together (.one .empty) k),h,?_⟩
  intro I J A B F η s t
  exact h _ (F.names η em t.1) s t

variable {I J A B : Type} (F : Interpretation I J A B)
  (a : Block A) (b : Block B) (p : Formula Empty)

def joint : Sentence Empty Empty :=
  someTuple a b (F.assertion (.and substitution p))

theorem jointReading (em : Space.ClassicalCases) (h : Certified (joint F a b p)) :
    ∃ η : Values A B, (F.candidate η).Substitution ∧ (F.candidate η).Tests p := by
  obtain ⟨η,k⟩ := (forSomeTuple em a b (F.assertion (.and substitution p)) _ _).mp (Henkin.sound em h)
  have t := (F.assertionAt em η _).mp k
  exact ⟨η,(substitutionAt _).mp t.1,t.2⟩

def CanProve (p : Formula Empty) :=
  ∃ (I J A B : Type) (F : Interpretation I J A B) (a : Block A) (b : Block B),
    Certified (joint F a b p)

theorem noJoint (em : Space.ClassicalCases) (h : NoReading p) : ¬CanProve p := by
  rintro ⟨I,J,A,B,G,u,v,t⟩
  obtain ⟨η,s,k⟩ := jointReading G u v p em t
  exact h I J A B G η s k

theorem finiteObstruction (em : Space.ClassicalCases) :
    ∃ p, Part Tested p ∧ ¬CanProve p := by
  obtain ⟨p,k,_,h⟩ := readings em
  exact ⟨p,k,noJoint p em h⟩

theorem finiteZFC (em : Space.ClassicalCases) :
    ∃ p, Part ZFC p ∧ ¬CanProve p := by
  obtain ⟨p,k,h⟩ := finiteObstruction em
  exact ⟨p,k.weaken,h⟩

theorem noZFC (em : Space.ClassicalCases) (h : ∀ p, Part ZFC p → CanProve p) : False := by
  obtain ⟨p,k,t⟩ := finiteZFC em
  exact t (h p k)

end Approximation

end ReasonProblem.Diagrams.Reflection
