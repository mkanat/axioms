import ReasonProblem
import ReasonProblem.Line
import Lean.Util.CollectAxioms
import Lean.Elab.Command

open Lean

run_cmd do
  let env ← getEnv
  let mut count : Nat := 0
  for (name, info) in env.constants do
    unless (`ReasonProblem).isPrefixOf name do continue
    if info.isUnsafe then continue
    match info with
    | .axiomInfo _ => throwError "Unexpected axiom {name}"
    | .thmInfo _ | .defnInfo _ | .opaqueInfo _ =>
      for dep in ← Lean.collectAxioms name do
        unless [``propext, ``Classical.choice, ``Quot.sound].contains dep do
          throwError "{name} depends on unexpected axiom {dep}"
      count := count + 1
    | _ => pure ()
  if count == 0 then throwError "No ReasonProblem declarations found"
  logInfo m!"Checked {count} declarations in ReasonProblem."
