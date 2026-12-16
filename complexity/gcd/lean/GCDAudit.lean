import GCDThreshold
import GCDCompact
import GCDHelper
import GCDTreeExecution
import Lean.Util.CollectAxioms
import Lean.Elab.Command

open Lean

run_cmd do
  let env ← getEnv
  let mut count : Nat := 0
  for (name, info) in env.constants do
    unless (`ReasonGCD).isPrefixOf name do continue
    if info.isUnsafe then continue
    match info with
    | .axiomInfo _ => throwError "Unexpected axiom {name}"
    | .thmInfo _ | .defnInfo _ | .opaqueInfo _ =>
      for dep in ← Lean.collectAxioms name do
        unless [``propext, ``Classical.choice, ``Quot.sound].contains dep do
          throwError "{name} depends on unexpected axiom {dep}"
      count := count + 1
    | _ => pure ()
  logInfo m!"Checked {count} declarations in ReasonGCD."
