import ReasonProblem.Diagrams.CitationsUnderBinders

/-! Construct all required premises and all deduction nodes directly from the
matrix read at a leaf. A translated proof of a partial image uses two citations
with an extra binder. -/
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

def coreImage (s : Block V) (p : Matrix V) : Bundle regular s :=
  .image (SetLanguage.replacement p) (fork tip (Check.text (.more (.more s)) p))
    (congrArg (Option.map SetLanguage.replacement) (parsed _ _))

def coreTest (s : Block V) (q : Formula (Option V)) : Bundle regular s :=
  .test (SetLanguage.separation q) (fork tip (Check.text (.more s) q))
    (congrArg (Option.map SetLanguage.separation) (parsed _ _))

def specialImage (s : Block V) (p : Matrix (Option V)) : Bundle justImages s :=
  .image (withInput p) (fork tip (Check.text (.more (.more (.more s))) p))
    (congrArg (Option.map withInput) (parsed _ _))

def expandTest (s : Block V) (q : Matrix V) : Plan regular s :=
  ⟨testWithInput q,(coreTest (.more s) q).bind,testInput q⟩

def expandImage (s : Block V) (p : Matrix (Option V)) : Plan regular s :=
  ⟨withInput p,.join (coreImage (.more s) p).bind (coreTest (.more s) (.ex p)).bind,
    useInput p⟩

def reduceTest (s : Block V) (q : Formula (Option V)) : Plan justImages s :=
  ⟨SetLanguage.separation q,specialImage s (partialIdentity (ignoringSet q)),separate q⟩

def reduceImage (s : Block V) (p : Matrix V) : Plan justImages s :=
  ⟨SetLanguage.replacement p,specialImage s (ignoringInput p),recover p⟩

end SetProof.PartialImages

end ReasonProblem.Diagrams.Reflection
