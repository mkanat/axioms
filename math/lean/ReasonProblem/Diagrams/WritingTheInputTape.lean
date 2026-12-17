import ReasonProblem.Diagrams.SimulatingEachTapeMove

/-! Start with one task for the whole input. Each bracket
adds tasks for the right and left parts followed by a marker. The symbols
appear in prefix order since each new symbol is prepended. -/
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

def resume (todo written : Text) := nextText (nextText (.build todo written))
def pop := Text.take false left
def top := Text.take true left
def item := Text.take false top

def emit (b : Sign) := resume pop (.build (.constant b) right)

def descend := resume (.build (nextText (.take false item))
  (.build (nextText (.take true item)) (.build (.constant tip) pop))) right

def setup (s : Sign) :=
  compare left (.constant tip) (move s (.constant tip) right)
    (compare top (.constant tip) (emit bracketBit)
      (compare item (.constant tip) (emit blankBit) descend))

def Device.program (M : Device) : Program :=
  ⟨initial,compare (.take true .current) (.constant tip) (setup M.start) (compile M.plan)⟩

def step (M : Device) (s : Sign) := M.program.step.eval silent s

theorem inState (M : Device) (c : Config) : step M (state c) = output (event M.plan c) := by
  change (if equalParts (fork (task c.state) tip)
    then (setup M.start).eval silent (state c) else (compile M.plan).eval silent (state c)) = _
  rw [task,differentTip]
  exact tableAt c M.plan

theorem atEmpty (M : Device) (v : Sign) :
    step M (prepare tip v) = again (state ⟨M.start,tip,v⟩) := rfl

theorem atTask (M : Device) (z u v : Sign) :
    step M (prepare (fork z u) v) =
      (if equalParts (fork z tip) then again (prepare u (fork bracketBit v))
      else if equalParts (fork (tail z) tip) then again (prepare u (fork blankBit v))
      else again (prepare (fork (task (tail (tail z)))
        (fork (task (head (tail z))) (fork tip u))) v)) := by
  change (if equalParts (fork (fork z u) tip) then again (state ⟨M.start,tip,v⟩)
    else _) = _
  rw [differentTip]
  rfl

theorem atMark (M : Device) (u v : Sign) :
    step M (prepare (fork tip u) v) = again (prepare u (fork bracketBit v)) := by
  exact atTask M tip u v

theorem atBlank (M : Device) (u v : Sign) :
    step M (prepare (fork (task tip) u) v) = again (prepare u (fork blankBit v)) := by
  rw [atTask,task,differentTip]
  rfl

theorem atBracket (M : Device) (x y u v : Sign) :
    step M (prepare (fork (task (fork x y)) u) v) =
      again (prepare (fork (task y) (fork (task x) (fork tip u))) v) := by
  rw [atTask,task,differentTip]
  change (if equalParts (fork (fork x y) tip) then again (prepare u (fork blankBit v))
    else again (prepare (fork (task y) (fork (task x) (fork tip u))) v)) = _
  rw [differentTip]
  rfl

end Tape

end Machine

end Target.Evidence

end ReasonProblem.Diagrams.Reflection
