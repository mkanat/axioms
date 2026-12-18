import ReasonProblem.Diagrams.TheSameConsistencyQuestion

/-! Identify the smaller premise class and its exact relation to the old
checker. The remaining scheme has all finite parameter closures. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace SetProof.PartialImages
open Check Completion Coding FiniteProof SetLanguage

open Henkin Sign
variable {V : Type} {s : Block V}

def Short (p : Statement) := (∃ i, base i = some p) ∨ Closure (@ImageInstance) p

theorem noTest (h : Closure (fun _ => False) (V := V) p) : False := by
  induction h with
  | start k => exact k
  | bind _ k => exact k

theorem shortSource : Supplies oneScheme Short := by
  intro p
  constructor
  · rintro ⟨u,h⟩
    cases u with
    | tip => exact (noValue h).elim
    | fork a i =>
      cases a with
      | tip => exact .inl ⟨i,h⟩
      | fork x y =>
        cases x with
        | fork => exact (noValue h).elim
        | tip =>
          cases y with
          | tip => exact (noTest (recognized never
              (show close justImages.tests _ .nil i = some p from h))).elim
          | fork l k =>
            cases l with
            | fork => exact (noValue h).elim
            | tip =>
              cases k with
              | tip => exact .inr (recognized imageExact
                  (show close readImage _ .nil i = some p from h))
              | fork => exact (noValue h).elim
  rintro (⟨i,h⟩|h)
  · exact ⟨fork Ink.name i,h⟩
  obtain ⟨i,e⟩ := (allInstances imageExact .nil p).mpr h
  exact ⟨fork Ink.pair i,e⟩

theorem shortProof (p : Statement) : proofFrom ZFC p ↔ proofFrom Short p :=
  (withoutCases p).symm.trans ((sameOne _).trans (verifies shortSource p))

end SetProof.PartialImages

end ReasonProblem.Diagrams.Reflection
