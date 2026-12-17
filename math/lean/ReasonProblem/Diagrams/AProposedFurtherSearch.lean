import ReasonProblem.Diagrams.OneAnswerForEveryFormula

/-! The challenge can be any way of adding more trial
writings to a given file. The responder computes an extension on which
every possible question in a specified list keeps its answer throughout
that further search. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace SetProof.Completion.Revision
open Sign Check Coding Space Approximation
open Henkin (Block)
open FiniteProof hiding no

variable {s b c : Sign}

theorem hitAt (q b : Sign) : hit q b = true ↔ Plan.marked b q := hitExactly _ _

def answer (H : Sign → Sign) : Sign → Sign → Sign
  | tip,b => b
  | fork q t,b =>
    let d := answer H t b
    if hit q d then d else if hit q (H d) then answer H t (H d) else d

def Quiet (H : Sign → Sign) (s b : Sign) :=
  ∀ q, Listed s q → Plan.marked (H b) q → Plan.marked b q

theorem Quiet.add {H : Sign → Sign} {q : Sign} (h : Quiet H s b)
    (t : Plan.marked (H b) q → Plan.marked b q) : Quiet H (fork q s) b := by
  intro i k
  rcases Patterns.listed.mp k with rfl|u
  · exact t
  exact h _ u

end SetProof.Completion.Revision

end ReasonProblem.Diagrams.Reflection
