import ReasonProblem.Diagrams.OneSchemeOrTwo

/-! Keep the eight fixed axioms unchanged. Vary the two scheme readers. In the
shortest list the Separation tag always fails. -/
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

structure Format where
  tests : InstanceReader
  images : InstanceReader

def readTest : InstanceReader := fun _ s u =>
  (parse (.more (.more s)) u).map testWithInput

def readImage : InstanceReader := fun _ s u =>
  (parse (.more (.more (.more s))) u).map withInput

def regular : Format := ⟨sep,rep⟩
def explicitInput : Format := ⟨readTest,readImage⟩
def justImages : Format := ⟨fun _ _ _ => none,readImage⟩

def source (r : Format) : Source
  | fork Ink.name i => base i
  | fork Ink.literal i => close r.tests _ .nil i
  | fork Ink.pair i => close r.images _ .nil i
  | _ => none

theorem regularReader (i : Sign) : source regular i = axioms i := rfl

def TestInstance (p : Formula V) := ∃ q, p = testWithInput q
def ImageInstance (p : Formula V) := ∃ q, p = withInput q

theorem testExact : Exact readTest (@TestInstance) := by
  intro V s p
  refine ⟨fun ⟨_,h⟩ => ?_,?_⟩
  · obtain ⟨q,_,e⟩ := mapped h
    exact ⟨q,e⟩
  rintro ⟨q,rfl⟩
  exact ⟨_,congrArg (Option.map testWithInput) (parsed (.more (.more s)) q)⟩

theorem imageExact : Exact readImage (@ImageInstance) := by
  intro V s p
  refine ⟨fun ⟨_,h⟩ => ?_,?_⟩
  · obtain ⟨q,_,e⟩ := mapped h
    exact ⟨q,e⟩
  rintro ⟨q,rfl⟩
  exact ⟨_,congrArg (Option.map withInput) (parsed (.more (.more (.more s))) q)⟩

theorem never : Exact justImages.tests (fun _ => False) := by
  intro V s p
  exact ⟨fun ⟨_,k⟩ => noValue k,False.elim⟩

end SetProof.PartialImages

end ReasonProblem.Diagrams.Reflection
