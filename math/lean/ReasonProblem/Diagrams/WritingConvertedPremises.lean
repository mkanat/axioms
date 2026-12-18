import ReasonProblem.Diagrams.ConvertingCitations

/-! Write the conjunction of citations. The premise reader reconstructs the
exact formula required by the conversion tree, for every bracketing of the
premises. -/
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

variable {r : Format}

theorem joinPremises {a b : Sign} {p q : Statement}
    (l : premises (source r) a = some p) (k : premises (source r) b = some q) :
    premises (source r) (fork a b) = some (.and p q) := by
  cases a with
  | tip => exact (noValue l).elim
  | fork => exact congrArg₂ (two Formula.and) l k

namespace Bundle

def marks : Bundle r (.nil) → Sign
  | .test _ u _ => fork tip (fork Ink.literal u)
  | .image _ u _ => fork tip (fork Ink.pair u)
  | .join l k => fork l.marks k.marks

theorem readMarks (d : Bundle r .nil) :
    premises (source r) d.marks = some d.content := by
  induction d with
  | test _ _ ok => exact ok
  | image _ _ ok => exact ok
  | join _ _ l k => exact joinPremises l k

end Bundle

structure Ready (r : Format) where
  before : Statement
  after : Statement
  marks : Sign
  valid : premises (source r) marks = some after
  tree : Deduction after before

def ready (p : Plan r .nil) : Ready r :=
  ⟨p.claim,p.citations.content,p.citations.marks,p.citations.readMarks,p.tree⟩

def Ready.join (l k : Ready r) : Ready r :=
  ⟨.and l.before k.before,.and l.after k.after,fork l.marks k.marks,
    joinPremises l.valid k.valid,.both (.pass (.left .given) l.tree) (.pass (.right .given) k.tree)⟩

def leaveFixed (r : Format) (i : Sign) : Option (Ready r) :=
  match h : base i with
  | none => none
  | some p => some ⟨p,p,fork tip (fork Ink.name i),h,.given⟩

theorem fixedBefore (r : Format) (i : Sign) :
    (leaveFixed r i).map Ready.before = base i := by
  unfold leaveFixed
  split <;> symm <;> assumption

end SetProof.PartialImages

end ReasonProblem.Diagrams.Reflection
