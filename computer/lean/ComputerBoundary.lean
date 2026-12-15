import ReasonComputer.Example
import ReasonComputer.Questions
import Lean.Elab.Command

-- Keep the proof of comparison downstream of the construction.
run_cmd do
  let env ← Lean.getEnv
  for name in [`Turing.TM2.step, `ReasonComputation.compile, `ReasonComputation.interpret] do
    if env.contains name then
      throwError "The construction imports {name}"
