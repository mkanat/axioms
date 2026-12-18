import ReasonProblem.Diagrams.ThreeFormatsForTheSchemes

/-! Store a tree of citations legal at a given block of variables. Binding a
new place raises each citation separately. The deduction makes their
conjunction available under the binder. -/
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

inductive Bundle (r : Format) (s : Block V) : Type 1 where
  | test (q : Formula V) (u : Sign) (ok : close r.tests _ s u = some q)
  | image (p : Formula V) (u : Sign) (ok : close r.images _ s u = some p)
  | join (l k : Bundle r s)

variable {r : Format}
namespace Bundle

def content : Bundle r s → Formula V
  | .test q _ _ => q
  | .image p _ _ => p
  | .join l k => .and l.content k.content

def bind : Bundle r (.more s) → Bundle r s
  | .test q u ok => .test (.all q) (fork (fork tip tip) u) (congrArg (Option.map Formula.all) ok)
  | .image p u ok => .image (.all p) (fork (fork tip tip) u) (congrArg (Option.map Formula.all) ok)
  | .join l k => .join l.bind k.bind

def expose (b : Bundle r (.more s)) : Deduction (older b.bind.content) b.content :=
  match b with
  | .test _ _ _ => atLatest .given
  | .image _ _ _ => atLatest .given
  | .join l k => .both (.pass (.left .given) l.expose) (.pass (.right .given) k.expose)

end Bundle

structure Plan (r : Format) (s : Block V) where
  claim : Formula V
  citations : Bundle r s
  tree : Deduction citations.content claim

def Plan.bind (d : Plan r (.more s)) : Plan r s :=
  ⟨.all d.claim,d.citations.bind,.general (.pass d.citations.expose d.tree)⟩

end SetProof.PartialImages

end ReasonProblem.Diagrams.Reflection
