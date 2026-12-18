import ReasonZFC.Diagrams.AddTests
import ReasonZFC.Diagrams.TestingTheSameInterpretation
import ReasonZFC.Diagrams.Systems
import ReasonZFC.Diagrams.CollectionLevels

import Lean.Elab.Command

open Lean in
run_cmd do
  let env ← getEnv
  for m in [`ReasonProblem.Counting, `ReasonProblem.CountingSpace, `ReasonProblem.Stages] do
    if env.header.moduleNames.contains m then
      throwError "The ZFC results import the optional counting comparison {m}"
