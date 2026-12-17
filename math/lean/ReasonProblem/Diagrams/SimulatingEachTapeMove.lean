import ReasonProblem.Diagrams.EncodingTapeInputs

/-! Compile the finite transition table to comparisons and
bracketing instructions. Left moves, right moves and stationary writes
all work at the boundary of the currently written tape. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Target.Evidence
open Sign Carrier SelfNames

variable {U : Universe} [Fragment U] {K : Carrier U}

namespace Machine

namespace Tape

def move (s : Sign) (l r : Text) := nextText (pack (.constant s) l r)

def instruction : Instruction → Text
  | .yes => .constant tip
  | .no => .constant failed
  | .write a .right s => move s (.build (.constant a) left) (.take false right)
  | .write a .left s => move s (.take false left)
    (.build (.take true left) (.build (.constant a) (.take false right)))
  | .write a .stay s => move s left (.build (.constant a) (.take false right))

theorem instructionAt (c : Config) (i : Instruction) :
    (instruction i).eval silent (state c) = output (act c.left c.right i) := by
  cases i with
  | yes | no => rfl
  | write _ d _ => cases d <;> rfl

def compile : Table → Text
  | .default i => instruction i
  | .row s b i t => compare (.build control (.take true right))
    (.constant (fork s b)) (instruction i) (compile t)

theorem tableAt (c : Config) (p : Table) :
    (compile p).eval silent (state c) = output (event p c) := by
  induction p with
  | default i => exact instructionAt c i
  | row s b i p ih =>
    change (if equalParts (fork (fork c.state (head c.right)) (fork s b))
      then (instruction i).eval silent (state c) else (compile p).eval silent (state c)) =
      output (act c.left c.right (if equalParts (fork (fork c.state (head c.right)) (fork s b))
        then i else p.lookup c.state (head c.right)))
    cases equalParts (fork (fork c.state (head c.right)) (fork s b))
    · exact ih
    exact instructionAt c i

def initial := nextText (.build (.build (nextText .current) (.constant tip)) (.constant tip))

theorem initialAt (s : Sign) :
    initial.eval silent s = prepare (fork (task s) tip) tip := rfl

end Tape

end Machine

end Target.Evidence

end ReasonProblem.Diagrams.Reflection
