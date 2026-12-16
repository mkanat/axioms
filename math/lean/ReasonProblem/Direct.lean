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
import ReasonProblem.Approximation.Write
import ReasonProblem.Approximation.Order
import ReasonProblem.Approximation.Product
import ReasonProblem.Approximation.Limit
import ReasonProblem.Approximation.Supremum
import ReasonProblem.Approximation.Obstruction
import ReasonProblem.Approximation.Optimize
import ReasonProblem.Approximation.Irrational
import ReasonProblem.Approximation.Witness
import ReasonProblem.Signed.Reciprocal
import ReasonProblem.Signed.Limit
import ReasonProblem.Signed.Supremum
import ReasonProblem.Signed.Points
import ReasonProblem.Interpreter.Simulate
import ReasonProblem.Interpreter.Diagonal
import ReasonProblem.Series.Omission
import ReasonProblem.Series.Equivalent
import ReasonProblem.Interpreter.Certificates
import ReasonProblem.Series.BothWays
import ReasonProblem.Derivation.Separate
import ReasonProblem.Derivation.Delay
import ReasonProblem.Classical.Collection
import ReasonProblem.Coding.Limits
import ReasonProblem.Coding.Truth
import ReasonProblem.Proofs.Incompleteness
import ReasonProblem.Proofs.Negative
import ReasonProblem.Proofs.Representation
import ReasonProblem.Proofs.Collection
import ReasonProblem.Formation.Inscription
import ReasonProblem.Formation.Start
import ReasonProblem.Foundations.Objects
import ReasonProblem.Foundations.Records
import ReasonProblem.Foundations.Facts
import ReasonProblem.Foundations.Open
import ReasonProblem.Foundations.Dispatch
import ReasonProblem.Foundations.Unwind
import ReasonProblem.Approximation.Gap
import ReasonProblem.Approximation.Independent
import ReasonProblem.Approximation.Parameters
import ReasonProblem.Rules.Repair
import ReasonProblem.Approximation.Arguments
import ReasonProblem.Signed.Correction
import ReasonProblem.Questions.Comprehension
import ReasonProblem.Questions.Transform
import ReasonProblem.Questions.Transfer
import ReasonProblem.Questions.Truth
import ReasonProblem.Questions.Independent
import ReasonProblem.Questions.Lines
import ReasonProblem.Questions.Steps
import ReasonProblem.Questions.Verify
import ReasonProblem.Questions.Tests
import ReasonProblem.Questions.Arguments
import ReasonProblem.Questions.Participants
import ReasonProblem.Questions.Least
import ReasonProblem.Questions.Dual
import ReasonProblem.Rewriting.Compare
import ReasonProblem.Rewriting.Induction
import ReasonProblem.Rewriting.Limits
import ReasonProblem.Rewriting.Link
import ReasonProblem.Prediction.Search
import ReasonProblem.Ground.Minimum
import ReasonProblem.Ground.Stage
import ReasonProblem.Ground.Execution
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
  for name in env.header.moduleNames do
    for root in [`ReasonProblem.Interpret, `ReasonProblem.Translation] do
      if root.isPrefixOf name then
        throwError "A comparison with conventional mathematics entered the direct proofs: {name}"
