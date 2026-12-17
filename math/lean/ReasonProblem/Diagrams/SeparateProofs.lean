import ReasonProblem.Diagrams.FiniteInterpretations

/-! For the same finite list one can also ask for a separate proof of each
member, with the parameters required by a shared condition or with no
parameters at all. There need be no rule joining assumptions from different
proofs. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Approximation
open Henkin SetProof Target Coding Sign

theorem parts {S : Formula Empty → Prop} {p : Formula Empty} {D : Candidate}
    (h : Part S p) (k : ∀ a, S a → D.Tests a) : D.Tests p := by
  induction h with
  | one t => exact k _ t
  | together _ _ l r => exact ⟨l,r⟩

def FixedList (p : Formula Empty) :=
  ∃ (I J : Type) (F : Interpretation I J Empty Empty),
    Certified (F.fixed substitution) ∧ Part (fun a => Certified (F.fixed a)) p

def CommonList (p : Formula Empty) :=
  ∃ (I J A B : Type) (F : Interpretation I J A B) (a : Block A) (b : Block B)
    (r : Sentence A B), Certified (Interpretation.supplied a b r) ∧
    Certified (F.required a b r substitution) ∧
    Part (fun u => Certified (F.required a b r u)) p

variable {p : Formula Empty}

theorem noFixedList (em : Space.ClassicalCases) (h : NoReading p) : ¬FixedList p := by
  rintro ⟨I,J,F,s,k⟩
  exact h I J Empty Empty F _ ((substitutionAt _).mp (F.fixedTest em _ s))
    (parts k (fun a t => F.fixedTest em a t))

theorem noCommonList (em : Space.ClassicalCases) (h : NoReading p) : ¬CommonList p := by
  rintro ⟨I,J,A,B,F,a,b,r,l,s,k⟩
  obtain ⟨η,u⟩ := Interpretation.obtainParameters a b r em l
  have g := F.testWith a b r em (η := η) u
  exact h I J A B F η ((substitutionAt _).mp (g _ s)) (parts k g)

theorem oneList (em : Space.ClassicalCases) :
    ∃ p, Part Tested p ∧ Part ZFC p ∧ ¬FixedList p ∧ ¬CommonList p ∧ ¬CanProve p := by
  obtain ⟨p,k,_,h⟩ := readings em
  exact ⟨p,k,k.weaken,noFixedList em h,noCommonList em h,noJoint p em h⟩

end Approximation

end ReasonProblem.Diagrams.Reflection
