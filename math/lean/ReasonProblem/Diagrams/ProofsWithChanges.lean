import ReasonProblem.Diagrams.ReadingRecords

/-! Test what would follow if the proof system granted every instance of the
iteration scheme. A finite part of set theory still has no provable
interpretation, even allowing a new interpretation and fresh parameters for
every finite demand. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Change
open Sign Space

open Henkin

open Approximation SetProof

abbrev Claim := Sentence Empty Empty

inductive WithChanges : Claim → Prop where
  | proved {p} : Certified p → WithChanges p
  | grant {N V} (S : Specification N V) (a : Block N) (b : Block V) :
      WithChanges (S.instanceAt a b)
  | join {p q} : WithChanges p → WithChanges q → WithChanges (.and p q)
  | applyTo {p q} : WithChanges (.imp p q) → WithChanges p → WithChanges q

theorem WithChanges.sound (em : ClassicalCases) {p : Claim} (k : WithChanges p) :
    Means p Empty.elim Empty.elim := by
  induction k with
  | proved h => exact Henkin.sound em h
  | grant s a b => exact s.holds em a b
  | join _ _ l r => exact ⟨l,r⟩
  | applyTo _ _ l r => exact l r

def WithRecords (p : Formula Empty) :=
  ∃ (I J A B : Type) (F : Interpretation I J A B) (a : Block A) (b : Block B),
    WithChanges (joint F a b p)

theorem includesBase {p : Formula Empty} (h : CanProve p) : WithRecords p :=
  let ⟨I,J,A,B,F,a,b,k⟩ := h
  ⟨I,J,A,B,F,a,b,.proved k⟩

theorem limit (em : ClassicalCases) :
    ∃ p, Part Tested p ∧ Part ZFC p ∧ ¬WithRecords p := by
  obtain ⟨p,k,_,h⟩ := readings em
  refine ⟨p,k,k.weaken,?_⟩
  rintro ⟨I,J,A,B,F,a,b,u⟩
  obtain ⟨η,m⟩ := (forSomeTuple em a b (F.assertion (.and substitution p)) _ _).mp (u.sound em)
  have t := (F.assertionAt em η _).mp m
  exact h I J A B F η ((substitutionAt _).mp t.1) t.2

theorem noZFC (em : ClassicalCases) (h : ∀ p, Part ZFC p → WithRecords p) : False :=
  let ⟨p,_,k,t⟩ := limit em
  t (h p k)

end Change

end ReasonProblem.Diagrams.Reflection
