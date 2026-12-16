import ReasonProblem.Ratios
import ReasonProblem.Completions
import ReasonProblem.Bounded
import ReasonProblem.FiniteRule
import ReasonProblem.Decision
import ReasonProblem.Logic.Realize
import ReasonProblem.Logic.Extraction
import ReasonProblem.Logic.Examples
import ReasonProblem.Logic.Source
import ReasonProblem.Logic.InputOutput
import ReasonProblem.Reading.Check
import ReasonProblem.Storage.Proof
import ReasonProblem.Reading.Extract
import ReasonProblem.Storage.Controller
import ReasonProblem.Storage.Minimum
import ReasonProblem.Finite.Search
import ReasonProblem.Finite.Choice
import ReasonProblem.Finite.Formula
import ReasonProblem.Rules.Bounds
import ReasonProblem.Rules.Least
import ReasonProblem.Rules.Quantify
import ReasonProblem.Rules.TwoSorts
import ReasonProblem.Rules.Evidence
import Lean.Elab.Command

/-! Check the transitive imports of arithmetic, comparison and finite evidence
before bringing in the optional interpretations of numbers as set codes or
counts of histories. Mathlib remains the surrounding proof language. -/
open Lean

run_cmd do
  let env ← getEnv
  for name in [`ReasonProblem.Counting, `ReasonProblem.CountingSpace,
      `ReasonProblem.Stages, `ReasonProblem.FiniteSets, `ReasonProblem.Collapse] do
    if env.header.moduleNames.contains name then
      throwError "unexpected import in the direct Collection development: {name}"
