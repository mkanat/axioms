import ReasonProblem.Diagrams.WritingTheFirstDecision

/-! Bundle the grants into a single premise. A proof with this premise is a proof of
the corresponding implication in the original calculus. -/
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
open Reading

abbrev ClosedText := Sentence Empty Empty

def grants : ClosedText :=
  .and noLabels (.and canCreate (.and headAndTail (.and persistence
    (.and everyStock (.and common directions)))))

def FromSpace (p : ClosedText) := Certified (.imp grants p)

def Holds (p : ClosedText) := Means p Empty.elim Empty.elim

theorem holds (em : Space.ClassicalCases) : Holds grants := by
  let _ : Cases := ⟨em⟩
  exact ⟨emptyStart,canAdd,headAndTailAt,retains,completed em,uniform,freedom⟩

theorem stillSound (em : Space.ClassicalCases) {p : ClosedText} (h : FromSpace p) :
    Holds p :=
  (Henkin.sound em (p := .imp grants p) h) (holds em)
end

/-! Allow joint or separate proofs, with any fixed finite tuples of signs and
predicate letters. All that the obstruction requires of the proofs is soundness at
this one model. -/
section
open Approximation SetProof
namespace Attempt

def Fixed (P : ClosedText → Prop) (p : Formula Empty) :=
  ∃ (I J : Type) (F : Interpretation I J Empty Empty),
    P (F.fixed substitution) ∧ Part (fun a => P (F.fixed a)) p

def Common (P : ClosedText → Prop) (p : Formula Empty) :=
  ∃ (I J A B : Type) (F : Interpretation I J A B) (a : Block A) (b : Block B)
    (r : Sentence A B), P (Interpretation.supplied a b r) ∧
    P (F.required a b r substitution) ∧ Part (fun u => P (F.required a b r u)) p

def Joint (P : ClosedText → Prop) (p : Formula Empty) :=
  ∃ (I J A B : Type) (F : Interpretation I J A B) (a : Block A) (b : Block B),
    P (joint F a b p)

variable {P : ClosedText → Prop} {p : Formula Empty}
variable (em : Space.ClassicalCases) (check : ∀ {q}, P q → Holds q) (h : NoReading p)
include em check h

theorem noFixed : ¬Fixed P p := by
  rintro ⟨I,J,F,s,k⟩
  let η : Values Empty Empty := ⟨Empty.elim,Empty.elim⟩
  have test : ∀ q, P (F.fixed q) → (F.candidate η).Tests q := by
    intro q l
    exact (Interpretation.translated (F := F) (η := η) (θ := ⟨Empty.elim,Empty.elim⟩)
      (ρ := Empty.elim) (δ := Empty.elim) (e := Empty.elim) (τ := Empty.elim)
      em q ⟨fun i => i.elim,fun i => i.elim⟩ (fun i => i.elim)).mp (check l)
  exact h I J Empty Empty F η ((substitutionAt _).mp (test _ s)) (parts k test)

theorem noJoint : ¬Joint P p := by
  rintro ⟨I,J,A,B,F,a,b,k⟩
  obtain ⟨η,v⟩ := (forSomeTuple em a b (F.assertion (.and substitution p)) _ _).mp (check k)
  have t := (F.assertionAt em η _).mp v
  exact h I J A B F η ((substitutionAt _).mp t.1) t.2

end Attempt
end

/-! One finite list defeats all three forms of translation. Even the grants of a
coherent table and the three possible initial answers leave the obstruction in
place. -/
section
open Approximation SetProof
namespace Attempt

theorem noCommon {P : ClosedText → Prop} {p : Formula Empty}
    (em : Space.ClassicalCases) (check : ∀ {q}, P q → Holds q) (h : NoReading p) :
    ¬Common P p := by
  rintro ⟨I,J,A,B,F,a,b,r,u,s,k⟩
  obtain ⟨η,v⟩ := (forSomeTuple em a b (Interpretation.givenParameters r) _ _).mp (check u)
  have test : ∀ q, P (F.required a b r q) → (F.candidate η).Tests q := by
    intro q w
    have t := (forAllTuples a b (.imp (Interpretation.givenParameters r)
      (F.assertion q)) _ _).mp (check w)
    exact (F.assertionAt em η q).mp (t η v)
  exact h I J A B F η ((substitutionAt _).mp (test _ s)) (parts k test)

def Fails (P : ClosedText → Prop) (p : Formula Empty) :=
  ¬Fixed P p ∧ ¬Common P p ∧ ¬Joint P p

theorem allSound (em : Space.ClassicalCases) :
    ∃ p, Part Tested p ∧ Part ZFC p ∧
      ∀ P : ClosedText → Prop, (∀ {q}, P q → Holds q) → Fails P p := by
  obtain ⟨p,k,_,h⟩ := readings em
  exact ⟨p,k,k.weaken,fun _ g => ⟨noFixed em g h,noCommon em g h,noJoint em g h⟩⟩

theorem withCompletions (em : Space.ClassicalCases) :
    ∃ p, Part Tested p ∧ Part ZFC p ∧ Fails FromSpace p := by
  obtain ⟨p,t,h,k⟩ := allSound em
  exact ⟨p,t,h,k _ (stillSound em)⟩

end Attempt
end

end Henkin.Drawing

end ReasonProblem.Diagrams.Reflection
