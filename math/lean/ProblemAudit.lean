import ReasonProblem
import ReasonProblem.Stages
import ReasonProblem.Line
import ReasonProblem.Storage.LineComparison
import ReasonProblem.Translation.Participants
import Lean.Util.CollectAxioms
import Lean.Elab.Command

open Lean

/- The programs and arithmetic proofs below have a stricter check.
The ambient geometric interpretations use the space project's audit. -/
private def arithmeticCore : List Name :=
  [`ReasonProblem.Attach, `ReasonProblem.Arithmetic, `ReasonProblem.Spelling]

private def strictNamespaces : List Name := arithmeticCore ++
  [`ReasonProblem.Structural,
   `ReasonProblem.Script,
   `ReasonProblem.Written,
   `ReasonProblem.Reading,
   `ReasonProblem.Quantity,
   `ReasonProblem.Selection,
   `ReasonProblem.Instructions,
   `ReasonProblem.BoundedQuestion,
   `ReasonProblem.Observe,
   `ReasonProblem.Majorant,
   `ReasonProblem.BinaryRule,
   `ReasonProblem.Quantify,
   `ReasonProblem.Arity,
   `ReasonProblem.Ratio,
   `ReasonProblem.Measure,
   `ReasonProblem.Simulate,
   `ReasonProblem.Thirds,
   `ReasonProblem.Derivation,
   `ReasonProblem.Diagrams,
   `ReasonProblem.Digits,
   `ReasonProblem.Describe,
   `ReasonProblem.Numbering,
   `ReasonProblem.Formation,
   `ReasonProblem.Current.Count,
   `ReasonProblem.Current.zero,
   `ReasonProblem.Current.next,
   `ReasonProblem.Current.plus,
   `ReasonProblem.Current.times,
   `ReasonProblem.Current.useAt,
   `ReasonProblem.Numerals.wrap,
   `ReasonProblem.Numerals.Numeral,
   `ReasonProblem.Numerals.fold,
   `ReasonProblem.Numerals.add,
   `ReasonProblem.Numerals.mul,
   `ReasonProblem.Numerals.addition,
   `ReasonProblem.Numerals.multiplication,
   `ReasonProblem.Realize.legal,
   `ReasonProblem.Realize.can_use,
   `ReasonProblem.Realize.faithful,
   `ReasonProblem.Inscription.spell,
   `ReasonProblem.Inscription.legal,
   `ReasonProblem.Inscription.distinct,
   `ReasonProblem.Inscription.store,
   `ReasonProblem.Inscription.writing,
   `ReasonProblem.InputOutput.calculate,
   `ReasonProblem.InputOutput.computes,
   `ReasonProblem.InputOutput.task,
   `ReasonProblem.InputOutput.proved,
   `ReasonProblem.InputOutput.legal_output,
   `ReasonProblem.Answers,
   `ReasonProblem.Consequence.Forces,
   `ReasonProblem.Consequence.implication,
   `ReasonProblem.Consequence.universal,
   `ReasonProblem.Consequence.conservative,
   `ReasonProblem.Consequence.undecided,
   `ReasonProblem.Consequence.Formula,
   `ReasonProblem.Consequence.eval,
   `ReasonProblem.Consequence.support,
   `ReasonProblem.Consequence.Proof,
   `ReasonProblem.Consequence.Agrees,
   `ReasonProblem.Consequence.caseOf,
   `ReasonProblem.Consequence.occurrence,
   `ReasonProblem.Consequence.sound,
   `ReasonProblem.Consequence.leaf,
   `ReasonProblem.Consequence.split_readable,
   `ReasonProblem.Consequence.readable,
   `ReasonProblem.Questions,
   `ReasonProblem.Rewriting,
   `ReasonProblem.Prediction,
   `ReasonProblem.Possibility.Window,
   `ReasonProblem.Possibility.Reader,
   `ReasonProblem.Possibility.Representation,
   `ReasonProblem.Possibility.Writing,
   `ReasonProblem.Freedom.Read,
   `ReasonProblem.Continuum.Request,
   `ReasonProblem.Continuum.Order,
   `ReasonProblem.Continuum.Scan,
   `ReasonProblem.Higher.Loop,
   `ReasonProblem.Quantifiers.Row,
   `ReasonProblem.Higher.Diagonal,
   `ReasonProblem.Ground]

/- Check source files as well as names. In these files one also finds
ambient proofs about the space laws, conventional comparisons or the
earlier formulations. All their strict declarations are still checked.
In every other file the only exceptions are notation declarations. -/
private def ambientFiles : List Name :=
  ([`Bounded, `Classical.Collection, `Collapse, `Completions, `Consequence, `Counting,
   `CountingSpace, `Current, `Cuts, `Decision, `Effective, `Effects, `Evidence,
   `Finite.Comparison, `FiniteRule, `FiniteSets, `FirstSuccess, `Formation.Start,
   `Foundations.Endpoint, `Foundations.Open, `Foundations.Unwind, `GCD, `Generation,
   `Ground.Opaque, `Ground.Stage, `Interpret.Balance, `Interpret.Coverage, `Interpret.Names,
   `Interpret.Omission, `Interpret.Ratio, `Line, `LineTests, `Logic.Contribution,
   `Logic.InputOutput, `Logic.Realize, `Logic.Recognize, `Logic.Roles,
   `Logic.TransferInduction, `NumeralQuestion, `Numerals, `Objects, `Patterns,
   `Possibility.Bounds, `Possibility.Completion, `Possibility.Consistency,
   `Possibility.Examples, `Possibility.Records, `Possibility.Selection,
   `Possibility.Separation, `Possibility.Strategies, `Possibility.Uniformity,
   `Possibility.Answers, `Possibility.Cover, `Possibility.Decode, `Possibility.Dependence,
   `Possibility.Forcing, `Possibility.Intervals, `Possibility.Legal, `Possibility.Predicates,
   `Possibility.Sentences, `Possibility.Signs, `Possibility.Symbolic, `Possibility.Systems,
   `FiniteRecord.Box, `FiniteRecord.Comparison, `FiniteRecord.Determination,
   `FiniteRecord.Enumeration, `FiniteRecord.Limits, `FiniteRecord.Mesh,
   `FiniteRecord.Observation, `FiniteRecord.Preserve, `FiniteRecord.Programs,
   `FiniteRecord.Rational, `FiniteRecord.Search, `FiniteRecord.Shares, `FiniteRecord.Signs,
   `FiniteRecord.Table, `FiniteRecord.Tests, `FiniteRecord.Ties, `FiniteRecord.Uniform,
   `FiniteRecord.Walking,
   `Freedom.Across, `Freedom.Batch, `Freedom.Bounded, `Freedom.Half, `Freedom.Lower,
   `Freedom.Mix, `Freedom.Nested, `Freedom.Path, `Freedom.Patterns, `Freedom.Ratio,
   `Freedom.Size, `Freedom.Threshold, `Freedom.Together, `Freedom.Upper, `Freedom.Windows,
   `Freedom.Examples, `Freedom.Forced,
   `Continuum.Affine, `Continuum.Approach, `Continuum.Arithmetic, `Continuum.Comparison,
   `Continuum.Convergence, `Continuum.Crossing, `Continuum.Exact, `Continuum.Grid,
   `Continuum.Line, `Continuum.Neighborhood, `Continuum.Rational, `Continuum.Sequence,
   `Continuum.Strategy, `Continuum.Suprema,
   `Higher.Approximate, `Higher.Bundle, `Higher.Capacity, `Higher.Characterization,
   `Higher.Classification, `Higher.Example, `Higher.Execution, `Higher.Expand, `Higher.Names,
   `Higher.OutputRule, `Higher.Reports, `Higher.Return, `Higher.Separation, `Higher.Tables,
   `Higher.Trials, `Higher.TryTree, `Higher.Values,
   `Quantifiers.Base, `Quantifiers.Beyond, `Quantifiers.Both, `Quantifiers.Consistent,
   `Quantifiers.Converse, `Quantifiers.Countable, `Quantifiers.Evidence, `Quantifiers.First,
   `Quantifiers.Interpreter, `Quantifiers.Levels, `Quantifiers.Local, `Quantifiers.Names,
   `Quantifiers.Range, `Quantifiers.Recoding, `Quantifiers.Run, `Quantifiers.Separate,
   `Quantifiers.Strict, `Quantifiers.Systems, `Quantifiers.Transfer, `Quantifiers.Universal,
   `Quantifiers.Verification, `Quantifiers.Witness, `Quantifiers.Example, `Quantifiers.Rows,
   `Quantifiers.Marked, `Quantifiers.Difference,
   `Recognition.Arithmetic, `Recognition.Boundary, `Recognition.Branches,
   `Recognition.Calculate, `Recognition.Certificates, `Recognition.Control,
   `Recognition.Countable, `Recognition.Cylinders, `Recognition.Descriptions,
   `Recognition.Device, `Recognition.Diagonal, `Recognition.Exact, `Recognition.Examples,
   `Recognition.Families, `Recognition.Guess, `Recognition.Lengths, `Recognition.Lists,
   `Recognition.Necessary, `Recognition.Play, `Recognition.Recover, `Recognition.Replay,
   `Recognition.Requests, `Recognition.Scan, `Recognition.Splitting, `Recognition.Sufficient,
   `Recognition.Together, `Recognition.Transcripts, `Recognition.Uniform, `Recognition.Unions,
   `Recognition.Visits,
   `PresentDiagram, `Proofs.Collection, `Questions.Participants, `Ratios, `Requirements,
   `Rewriting.Link, `Rules.Comparison, `SmallModel, `StabilitySearch, `Stages, `Stock,
   `Storage.Controller, `Storage.Coverage, `Storage.Inscription, `Storage.LineComparison,
   `Storage.Minimum, `Storage.Prefix, `Storage.Proof, `Storage.Question, `Storage.Read,
   `Storage.Stack, `Transfer, `Translation.Analysis, `Translation.Certificates,
   `Translation.Controller, `Translation.Delay, `Translation.Delivery, `Translation.Forecast,
   `Translation.Format, `Translation.Limit, `Translation.Machine, `Translation.Occurrence,
   `Translation.Output, `Translation.Pairing, `Translation.Participants, `Translation.Predictor,
   `Translation.Primitive, `Translation.Rate, `Translation.Rational, `Translation.Single,
   `Translation.Strict, `Translation.Supremum, `Translation.Survey]).map (fun m => `ReasonProblem ++ m)

private def isNotation (info : ConstantInfo) : Bool :=
  if let .defnInfo _ := info then
    [`CollectionOrderSyntax, `CollectionRatioSyntax, `BalanceNotation,
      `MeasureNotation, `MembershipSyntax].any (·.isPrefixOf info.name) &&
    [``Lean.Macro, ``Lean.ParserDescr, ``Lean.TrailingParserDescr,
      ``Lean.PrettyPrinter.Unexpander].any info.type.isConstOf
  else false

private def programs : List Name :=
  [``ReasonProblem.Roles.fill, ``ReasonProblem.Roles.same, ``ReasonProblem.Roles.legal,
   ``ReasonProblem.Roles.allowed, ``ReasonProblem.Recognize.read, ``ReasonProblem.Realize.accept]

private partial def visitDependencies (env : Environment) (n : Name) :
    StateM NameSet Unit := do
  if (← get).contains n then return
  modify (·.insert n)
  if let some info := env.checked.get.find? n then
    for dep in info.getUsedConstantsAsSet do visitDependencies env dep

/- Audit by source module, including private and generated declarations.
Check the directory too so an unimported paper cannot silently pass. -/
private def historyModules :=
  [`ReasonProblem.Counting, `ReasonProblem.CountingSpace, `ReasonProblem.Stages]

private def coreName (n : Name) :=
  strictNamespaces.any (·.isPrefixOf (privateToUserName n))

private def originAllowed (moduleName n : Name) : Bool :=
  if (`Init).isPrefixOf moduleName then true
  else if (`ReasonProblem).isPrefixOf moduleName then coreName n
  else if moduleName == `ReasonSpace.Foundations.Core then (`ReasonSpace.Term).isPrefixOf n
  else if moduleName == `ReasonSpace.Foundations.Regrouping then
    [`ReasonSpace.Paper.Legal, `ReasonSpace.Paper.Regroup].any (·.isPrefixOf n)
  else if moduleName == `Mathlib.Basic.ExistsUnique then
    (`ExistsUnique).isPrefixOf (privateToUserName n)
  else moduleName == `Batteries.Logic && n == `congrArg₂

set_option maxHeartbeats 8000000 in
run_cmd do
  let env ← getEnv
  let root := ((System.FilePath.mk (← getFileName)).parent.getD ".") / "ReasonProblem"
  let files ← root.walkDir
  let mut sources : Nat := 0
  for p in files do
    unless p.extension == some "lean" do continue
    let parts := (p.withExtension "").components.drop root.components.length
    let target := parts.foldl Name.str `ReasonProblem
    unless env.header.moduleNames.contains target do
      throwError "Unexamined mathematics file {p}"
    sources := sources + 1
  if sources == 0 then throwError "No mathematics source files found at {root}"
  for name in programs do
    unless (← Lean.collectAxioms name).isEmpty do throwError "Axiom in program {name}"
  let mut coreDeps : NameSet := {}
  let mut ordinary : NameSet := {}
  let mut count : Nat := 0
  let mut strict : Nat := 0
  let mut ambient : NameSet := {}
  let mut checked : NameSet := {}
  for m in env.header.moduleNames do
    unless (`ReasonProblem).isPrefixOf m do continue
    let some i := env.getModuleIdx? m | throwError "Missing module {m}"
    for info in env.header.moduleData[i]!.constants do
      let name := info.name
      if info.isUnsafe then
        -- Lean's code generator also supplies implementations of constructor tags.
        unless name.getPrefix.getString! == "ctorIdx" && name.getString! == "_impl" do
          throwError "Unexpected unsafe declaration {name}"
        continue
      if let .axiomInfo _ := info then throwError "Unexpected axiom {name}"
      unless historyModules.contains m do
        ordinary := ((visitDependencies env name).run ordinary).2
      let pureCore := strictNamespaces.filter (·.isPrefixOf (privateToUserName name))
      if pureCore.isEmpty && !isNotation info then
        unless ambientFiles.contains m do
          throwError "Outside the strict core in {m}: {name}"
        ambient := ambient.insert m
      unless pureCore.isEmpty do
        coreDeps := ((visitDependencies env name).run coreDeps).2
        strict := strict + 1
        for n in pureCore do checked := checked.insert n
      for dep in ← Lean.collectAxioms name do
        unless pureCore.isEmpty do
          throwError "{name} depends on {dep} in the axiom-free core"
        unless [``propext, ``Classical.choice, ``Quot.sound].contains dep do
          throwError "{name} depends on unexpected axiom {dep}"
      count := count + 1
  for m in ambientFiles do
    unless ambient.contains m do throwError "Unused ambient file exception {m}"
  for n in strictNamespaces do
    unless checked.contains n do throwError "Missing core namespace {n}"
  for n in coreDeps do
    let some i := env.getModuleIdxFor? n | throwError "Unknown origin for {n}"
    let m := env.header.moduleNames[i]!
    unless originAllowed m n do throwError "Unexpected dependency {n} from {m} in the core"
    if [`Nat, `Int, `Rat, `Real, `Set, `Quot].contains n then
      throwError "The strictly checked proofs refer to {n}"
  for n in [``ReasonProblem.Counting.History, ``ReasonSpace.Paper.Display.History,
      ``ReasonComputation.Stored, ``ReasonComputation.Pop, ``ReasonComputation.Push,
      ``ReasonComputation.Ready] do
    if ordinary.contains n then throwError "History or board dependency {n}"
  logInfo m!"Checked {sources} files and {count} safe declarations, {strict} in the strict core."

/- Imports alone do not show what a proof uses. For the interpretation
of sets, check even within the strict core. Its earlier inputs are finite
arithmetic, its written proof language, coding and the checks that the
two designated individuals give legal, distinct expressions. The direct
check of the grammar also inducts over the space paper's Legal judgment.
For the bound on a finite record, every unsigned ratio is at least zero. -/
run_cmd do
  let env ← getEnv
  let mut deps : NameSet := {}
  let mut intervals : NameSet := {}
  let mut comparisons : NameSet := {}
  /- For the interval construction only, track the specific finite ratio
  calculations used to exhibit a lawful line. Keep the existing test for
  all other proofs, including any declarations shared with the line. -/
  let mut estimates : NameSet := {}
  for n in [``ReasonProblem.Ratio.gap, ``ReasonProblem.Ratio.smaller,
      ``ReasonProblem.Ratio.two_parts, ``ReasonProblem.Ratio.eps_pos,
      ``ReasonProblem.Ratio.assoc_add, ``ReasonProblem.Ratio.le_one,
      ``ReasonProblem.Ratio.grow_right, ``ReasonProblem.Ratio.Le.not_lt] do
    estimates := ((visitDependencies env n).run estimates).2
  let mut formation : NameSet := {}
  for n in [``ReasonProblem.Formation.usable, ``ReasonProblem.Formation.exact,
      ``ReasonProblem.Spelling.names, ``ReasonProblem.Spelling.recover,
      ``ReasonProblem.Spelling.roundtrip, ``ReasonSpace.Paper.Legal.rec,
      ``ReasonProblem.Ratio.bottom] do
    formation := ((visitDependencies env n).run formation).2
  for m in env.header.moduleNames do
    unless (`ReasonProblem.Diagrams).isPrefixOf m do continue
    let some i := env.getModuleIdx? m | throwError "Missing module {m}"
    for info in env.header.moduleData[i]!.constants do
      unless isNotation info do
        if [`ReasonProblem.Diagrams.Reflection.Patterns,
            `ReasonProblem.Diagrams.Reflection.FiniteProof.Comparison,
            `ReasonProblem.Diagrams.Reflection.SetProof.Check,
            `ReasonProblem.Diagrams.Reflection.SetProof.Completion,
            `ReasonProblem.Diagrams.Reflection.SetProof.Splits,
            `ReasonProblem.Diagrams.Reflection.Target.SelfNames,
            `ReasonProblem.Diagrams.Reflection.Target.Generation,
            `ReasonProblem.Diagrams.Reflection.Target.Rearrangement,
            `ReasonProblem.Diagrams.Reflection.Target.Evidence,
            `ReasonProblem.Diagrams.Reflection.SetProof.PartialImages].any
            (·.isPrefixOf (privateToUserName info.name)) then
          comparisons := ((visitDependencies env info.name).run comparisons).2
        if (`ReasonProblem.Diagrams.Reflection.Interval).isPrefixOf (privateToUserName info.name) then
          intervals := ((visitDependencies env info.name).run intervals).2
        else
          deps := ((visitDependencies env info.name).run deps).2
  let allDeps := intervals.foldl (fun s n => s.insert n) deps
  for n in allDeps do
    if !deps.contains n && (`ReasonProblem.Ratio).isPrefixOf n && estimates.contains n then continue
    let some i := env.getModuleIdxFor? n | throwError "Unknown origin for {n}"
    let m := env.header.moduleNames[i]!
    if (`Init).isPrefixOf m || n == ``congrArg₂ || formation.contains n then continue
    unless [`ReasonProblem.Diagrams, `ReasonSpace.Term, `ReasonProblem.Numerals,
        `ReasonProblem.Current, `ReasonProblem.Attach, `ReasonProblem.Arithmetic,
        `ReasonProblem.Script, `ReasonProblem.Written, `ReasonProblem.Quantity,
        `ReasonProblem.Selection, `ReasonProblem.Arity].any (·.isPrefixOf (privateToUserName n)) do
      throwError "Unaccounted input to the membership proofs: {n} from {m}"
  /- The adaptive reader traverses a numeral writing. Only its
  realization theorem needs the finite ratios used to exhibit a line. -/
  let mut prompts : NameSet := {}
  for k in [``ReasonProblem.Diagrams.Reflection.Interval.Possibility.examine,
      ``ReasonProblem.Diagrams.Reflection.Interval.Possibility.Consult,
      ``ReasonProblem.Diagrams.Reflection.Interval.Possibility.decoded,
      ``ReasonProblem.Diagrams.Reflection.Interval.Possibility.Tells,
      ``ReasonProblem.Diagrams.Reflection.Interval.Possibility.KnowsProofs] do
    prompts := ((visitDependencies env k).run prompts).2
  for n in prompts do
    if (`ReasonProblem.Ratio).isPrefixOf (privateToUserName n) then
      throwError "A finite reader uses ratio arithmetic: {n}"
  /- Check the original comparison trees given the three initial answers,
  the pattern and family arguments, the proof checker, completeness,
  classical citations, internal name tests, finite generation and
  membership exchanges, certificate tests, tape machines and provisional
  answers for dependencies on either ratio arithmetic or numeral writings. -/
  for k in [``ReasonProblem.Diagrams.Reflection.Interval.Axis.decide,
      ``ReasonProblem.Diagrams.Reflection.Interval.Axis.Evidence.sound,
      ``ReasonProblem.Diagrams.Reflection.Interval.Path.reflected,
      ``ReasonProblem.Diagrams.Reflection.Interval.Axis.byBalance] do
    comparisons := ((visitDependencies env k).run comparisons).2
  for n in comparisons do
    if [`ReasonProblem.Ratio, `ReasonProblem.Current.Count, `ReasonProblem.Numerals].any
        (·.isPrefixOf (privateToUserName n)) then
      throwError "Numerical dependency in comparisons, families or set deductions: {n}"
  for n in [``ReasonProblem.Diagrams.infinity, ``ReasonProblem.Diagrams.no_power,
      ``ReasonProblem.Diagrams.Reader.sentence, ``ReasonProblem.Diagrams.Coding.obstruction,
      ``ReasonProblem.Diagrams.Coding.Codes.finite_rows,
      ``ReasonProblem.Diagrams.Coding.Scheme.obstruction,
      ``ReasonProblem.Diagrams.Coding.Scheme.no_joint_interpretation,
      ``ReasonProblem.Diagrams.Reflection.actual,
      ``ReasonProblem.Diagrams.Reflection.Copy.reflect,
      ``ReasonProblem.Diagrams.Reflection.Raw.closed,
      ``ReasonProblem.Diagrams.Reflection.Raw.consistent,
      ``ReasonProblem.Diagrams.Reflection.Raw.no_proof,
      ``ReasonProblem.Diagrams.Reflection.Raw.unavailable,
      ``ReasonProblem.Diagrams.Reflection.Raw.no_denial,
      ``ReasonProblem.Diagrams.Reflection.one_trace,
      ``ReasonProblem.Diagrams.Reflection.Space.creation,
      ``ReasonProblem.Diagrams.Reflection.Space.paper_identity,
      ``ReasonProblem.Diagrams.Reflection.Space.paper_legal,
      ``ReasonProblem.Diagrams.Reflection.Space.lawsAt,
      ``ReasonProblem.Diagrams.Reflection.Space.forcesAt,
      ``ReasonProblem.Diagrams.Reflection.Raw.certificate_correct,
      ``ReasonProblem.Diagrams.Reflection.Raw.no_repeat_proof,
      ``ReasonProblem.Diagrams.Reflection.Space.threshold,
      ``ReasonProblem.Diagrams.Reflection.Space.anyRecord,
      ``ReasonProblem.Diagrams.Reflection.Space.Ask.tested,
      ``ReasonProblem.Diagrams.Reflection.Space.fixedAnswers,
      ``ReasonProblem.Diagrams.Reflection.Space.notAllPatterns,
      ``ReasonProblem.Diagrams.Reflection.FiniteProof.last_rule,
      ``ReasonProblem.Diagrams.Reflection.FiniteProof.Proof.sound,
      ``ReasonProblem.Diagrams.Reflection.FiniteProof.proves_infinity,
      ``ReasonProblem.Diagrams.Reflection.FiniteProof.refute_separation,
      ``ReasonProblem.Diagrams.Reflection.FiniteProof.refute_replacement,
      ``ReasonProblem.Diagrams.Reflection.FiniteProof.members,
      ``ReasonProblem.Diagrams.Reflection.FiniteProof.betweenNumbers,
      ``ReasonProblem.Diagrams.Reflection.FiniteProof.correspondence,
      ``ReasonProblem.Diagrams.Reflection.FiniteProof.correspondenceExact,
      ``ReasonProblem.Diagrams.Reflection.FiniteProof.readsAs,
      ``ReasonProblem.Diagrams.Reflection.FiniteProof.fragment,
      ``ReasonProblem.Diagrams.Reflection.FiniteProof.limits,
      ``ReasonProblem.Diagrams.Reflection.Henkin.possibleStart,
      ``ReasonProblem.Diagrams.Reflection.Henkin.unambiguous,
      ``ReasonProblem.Diagrams.Reflection.Henkin.generalizeN,
      ``ReasonProblem.Diagrams.Reflection.Henkin.generalizeP,
      ``ReasonProblem.Diagrams.Reflection.Henkin.At.consistent,
      ``ReasonProblem.Diagrams.Reflection.Henkin.Accept.complete,
      ``ReasonProblem.Diagrams.Reflection.Henkin.truth,
      ``ReasonProblem.Diagrams.Reflection.Henkin.sound,
      ``ReasonProblem.Diagrams.Reflection.Henkin.induct,
      ``ReasonProblem.Diagrams.Reflection.Henkin.comprehension,
      ``ReasonProblem.Diagrams.Reflection.Henkin.answerFalse,
      ``ReasonProblem.Diagrams.Reflection.Henkin.modelMark,
      ``ReasonProblem.Diagrams.Reflection.Henkin.FormulaOn.realizes,
      ``ReasonProblem.Diagrams.Reflection.Henkin.Atlas.total,
      ``ReasonProblem.Diagrams.Reflection.Henkin.Atlas.obstruction,
      ``ReasonProblem.Diagrams.Reflection.Henkin.noOmission,
      ``ReasonProblem.Diagrams.Reflection.Henkin.noCertificate,
      ``ReasonProblem.Diagrams.Reflection.Henkin.notDefinable,
      ``ReasonProblem.Diagrams.Reflection.Target.realizeSubset,
      ``ReasonProblem.Diagrams.Reflection.Target.carrier,
      ``ReasonProblem.Diagrams.Reflection.Target.Carrier.induction,
      ``ReasonProblem.Diagrams.Reflection.Target.Carrier.parts,
      ``ReasonProblem.Diagrams.Reflection.Target.orderedInj,
      ``ReasonProblem.Diagrams.Reflection.Target.Carrier.Operation.compatible,
      ``ReasonProblem.Diagrams.Reflection.Target.Carrier.Operation.equation,
      ``ReasonProblem.Diagrams.Reflection.Target.Carrier.Operation.unique,
      ``ReasonProblem.Diagrams.Reflection.Target.Carrier.valIn,
      ``ReasonProblem.Diagrams.Reflection.Target.Carrier.holdsEvery,
      ``ReasonProblem.Diagrams.Reflection.Target.Carrier.instanceRow,
      ``ReasonProblem.Diagrams.Reflection.Target.Carrier.inspectionClosed,
      ``ReasonProblem.Diagrams.Reflection.Target.Carrier.outputDenies,
      ``ReasonProblem.Diagrams.Reflection.Target.internalOmission,
      ``ReasonProblem.Diagrams.Reflection.Henkin.Presentation.contradiction,
      ``ReasonProblem.Diagrams.Reflection.Henkin.Chart.impossible,
      ``ReasonProblem.Diagrams.Reflection.SetProof.getSeparation,
      ``ReasonProblem.Diagrams.Reflection.Henkin.Candidate.Names.excluded,
      ``ReasonProblem.Diagrams.Reflection.Henkin.Interpretation.translated,
      ``ReasonProblem.Diagrams.Reflection.Henkin.Interpretation.names,
      ``ReasonProblem.Diagrams.Reflection.Henkin.Interpretation.noFixedZFC,
      ``ReasonProblem.Diagrams.Reflection.Henkin.Interpretation.noCommon,
      ``ReasonProblem.Diagrams.Reflection.Henkin.Interpretation.noCommonZFC,
      ``ReasonProblem.Diagrams.Reflection.Approximation.compact,
      ``ReasonProblem.Diagrams.Reflection.Approximation.reportAt,
      ``ReasonProblem.Diagrams.Reflection.Approximation.finite,
      ``ReasonProblem.Diagrams.Reflection.Approximation.readings,
      ``ReasonProblem.Diagrams.Reflection.Approximation.finiteObstruction,
      ``ReasonProblem.Diagrams.Reflection.Approximation.finiteZFC,
      ``ReasonProblem.Diagrams.Reflection.Approximation.noZFC,
      ``ReasonProblem.Diagrams.Reflection.Approximation.oneList,
      ``ReasonProblem.Diagrams.Reflection.Observer.firstStage,
      ``ReasonProblem.Diagrams.Reflection.Observer.insufficient,
      ``ReasonProblem.Diagrams.Reflection.Observer.directImpossible,
      ``ReasonProblem.Diagrams.Reflection.SetProof.Deduction.sound,
      ``ReasonProblem.Diagrams.Reflection.SetProof.allSingles,
      ``ReasonProblem.Diagrams.Reflection.SetProof.fromInfinity,
      ``ReasonProblem.Diagrams.Reflection.SetProof.fromPower,
      ``ReasonProblem.Diagrams.Reflection.FiniteProof.powerAtZero,
      ``ReasonProblem.Diagrams.Reflection.FiniteProof.proves_singletonScope,
      ``ReasonProblem.Diagrams.Reflection.FiniteProof.proves_powerScope,
      ``ReasonProblem.Diagrams.Reflection.Change.moveAt,
      ``ReasonProblem.Diagrams.Reflection.Change.responseAt,
      ``ReasonProblem.Diagrams.Reflection.Change.preservedAfter,
      ``ReasonProblem.Diagrams.Reflection.Change.Policy.covers,
      ``ReasonProblem.Diagrams.Reflection.Change.Policy.history,
      ``ReasonProblem.Diagrams.Reflection.Change.Policy.Run.uniqueAt,
      ``ReasonProblem.Diagrams.Reflection.Change.Specification.holds,
      ``ReasonProblem.Diagrams.Reflection.Change.limit,
      ``ReasonProblem.Diagrams.Reflection.Change.noZFC,
      ``ReasonProblem.Diagrams.Reflection.Change.schedules,
      ``ReasonProblem.Diagrams.Reflection.Change.missingSchedule,
      ``ReasonProblem.Diagrams.Reflection.Interval.Path.reflected,
      ``ReasonProblem.Diagrams.Reflection.Interval.Axis.decide,
      ``ReasonProblem.Diagrams.Reflection.Interval.Axis.Evidence.sound,
      ``ReasonProblem.Diagrams.Reflection.Interval.Axis.tieTest,
      ``ReasonProblem.Diagrams.Reflection.Interval.Axis.certified,
      ``ReasonProblem.Diagrams.Reflection.Interval.Line.lawful,
      ``ReasonProblem.Diagrams.Reflection.Interval.Line.anyStock,
      ``ReasonProblem.Diagrams.Reflection.Interval.Axis.consistent,
      ``ReasonProblem.Diagrams.Reflection.Interval.Axis.realizesAll,
      ``ReasonProblem.Diagrams.Reflection.Interval.Facing.allTests,
      ``ReasonProblem.Diagrams.Reflection.Interval.Axis.direct,
      ``ReasonProblem.Diagrams.Reflection.Interval.Four.direct,
      ``ReasonProblem.Diagrams.Reflection.Interval.Four.withFifth,
      ``ReasonProblem.Diagrams.Reflection.Interval.Axis.byBalance,
      ``ReasonProblem.Diagrams.Reflection.Interval.Axis.forcedExactly,
      ``ReasonProblem.Diagrams.Reflection.Interval.Axis.sameMiddle,
      ``ReasonProblem.Diagrams.Reflection.Interval.Axis.allTies,
      ``ReasonProblem.Diagrams.Reflection.Interval.Axis.classified,
      ``ReasonProblem.Diagrams.Reflection.Interval.Axis.wholeInterval,
      ``ReasonProblem.Diagrams.Reflection.Interval.Axis.conditionalIff,
      ``ReasonProblem.Diagrams.Reflection.Interval.Axis.withoutRecordIff,
      ``ReasonProblem.Diagrams.Reflection.Patterns.asks,
      ``ReasonProblem.Diagrams.Reflection.Patterns.Rule.compareAll,
      ``ReasonProblem.Diagrams.Reflection.Patterns.Rule.twoAnswers,
      ``ReasonProblem.Diagrams.Reflection.Patterns.noRecognition,
      ``ReasonProblem.Diagrams.Reflection.Patterns.hidesOne,
      ``ReasonProblem.Diagrams.Reflection.Patterns.finiteProbes,
      ``ReasonProblem.Diagrams.Reflection.Patterns.singletonProbes,
      ``ReasonProblem.Diagrams.Reflection.Patterns.adaptive,
      ``ReasonProblem.Diagrams.Reflection.Patterns.separates,
      ``ReasonProblem.Diagrams.Reflection.Patterns.Formulas.recovery,
      ``ReasonProblem.Diagrams.Reflection.Patterns.Formulas.overlapAt,
      ``ReasonProblem.Diagrams.Reflection.Patterns.Formulas.noUniform,
      ``ReasonProblem.Diagrams.Reflection.Patterns.Power.anyReading,
      ``ReasonProblem.Diagrams.Reflection.Patterns.Power.noRemoval,
      ``ReasonProblem.Diagrams.Reflection.Patterns.Power.emptyCriterion,
      ``ReasonProblem.Diagrams.Reflection.Patterns.Power.tooMany,
      ``ReasonProblem.Diagrams.Reflection.Patterns.Power.removal,
      ``ReasonProblem.Diagrams.Reflection.Patterns.Formulas.fullPower,
      ``ReasonProblem.Diagrams.Reflection.Patterns.Formulas.remaining,
      ``ReasonProblem.Diagrams.Reflection.Patterns.Formulas.images,
      ``ReasonProblem.Diagrams.Reflection.FiniteProof.Comparison.missing,
      ``ReasonProblem.Diagrams.Reflection.FiniteProof.Comparison.noUniversal,
      ``ReasonProblem.Diagrams.Reflection.FiniteProof.Comparison.strictlyMore,
      ``ReasonProblem.Diagrams.Reflection.FiniteProof.Comparison.Menu.finiteFamilies,
      ``ReasonProblem.Diagrams.Reflection.FiniteProof.Comparison.missedByAll,
      ``ReasonProblem.Diagrams.Reflection.SetProof.Check.byQuestion,
      ``ReasonProblem.Diagrams.Reflection.SetProof.Check.parsed,
      ``ReasonProblem.Diagrams.Reflection.SetProof.Check.written,
      ``ReasonProblem.Diagrams.Reflection.SetProof.Check.exactCheck,
      ``ReasonProblem.Diagrams.Reflection.SetProof.Check.allZFC,
      ``ReasonProblem.Diagrams.Reflection.SetProof.Check.allClassical,
      ``ReasonProblem.Diagrams.Reflection.SetProof.Check.premisesExact,
      ``ReasonProblem.Diagrams.Reflection.SetProof.Check.anyTarget,
      ``ReasonProblem.Diagrams.Reflection.SetProof.Check.verifiesZFC,
      ``ReasonProblem.Diagrams.Reflection.SetProof.Check.withoutCases,
      ``ReasonProblem.Diagrams.Reflection.SetProof.Check.soundZFC,
      ``ReasonProblem.Diagrams.Reflection.SetProof.Check.consistentIf,
      ``ReasonProblem.Diagrams.Reflection.SetProof.Check.noConflict,
      ``ReasonProblem.Diagrams.Reflection.SetProof.Check.finiteCheck,
      ``ReasonProblem.Diagrams.Reflection.SetProof.Check.noSingleton,
      ``ReasonProblem.Diagrams.Reflection.SetProof.Check.exactlyThree,
      ``ReasonProblem.Diagrams.Reflection.SetProof.Check.hasCitation,
      ``ReasonProblem.Diagrams.Reflection.SetProof.Check.limited,
      ``ReasonProblem.Diagrams.Reflection.SetProof.Check.sameWriting,
      ``ReasonProblem.Diagrams.Reflection.SetProof.Check.threeProofs,
      ``ReasonProblem.Diagrams.Reflection.SetProof.CheckedObstruction.separation,
      ``ReasonProblem.Diagrams.Reflection.SetProof.CheckedObstruction.noReflection,
      ``ReasonProblem.Diagrams.Reflection.SetProof.Completion.replay,
      ``ReasonProblem.Diagrams.Reflection.SetProof.Completion.openCase,
      ``ReasonProblem.Diagrams.Reflection.SetProof.Completion.original,
      ``ReasonProblem.Diagrams.Reflection.SetProof.Completion.refutation,
      ``ReasonProblem.Diagrams.Reflection.SetProof.Completion.fromWitness,
      ``ReasonProblem.Diagrams.Reflection.SetProof.Completion.fromCounter,
      ``ReasonProblem.Diagrams.Reflection.SetProof.Completion.Task.pending,
      ``ReasonProblem.Diagrams.Reflection.SetProof.Completion.Task.Accept.point,
      ``ReasonProblem.Diagrams.Reflection.SetProof.Completion.Task.Accept.every,
      ``ReasonProblem.Diagrams.Reflection.SetProof.Completion.Task.Accept.witness,
      ``ReasonProblem.Diagrams.Reflection.SetProof.Completion.sound,
      ``ReasonProblem.Diagrams.Reflection.SetProof.Completion.Task.equality,
      ``ReasonProblem.Diagrams.Reflection.SetProof.Completion.Task.reading,
      ``ReasonProblem.Diagrams.Reflection.SetProof.Completion.relativeComplete,
      ``ReasonProblem.Diagrams.Reflection.SetProof.Completion.counter,
      ``ReasonProblem.Diagrams.Reflection.SetProof.Completion.oneReading,
      ``ReasonProblem.Diagrams.Reflection.SetProof.Completion.possible,
      ``ReasonProblem.Diagrams.Reflection.SetProof.Completion.compact,
      ``ReasonProblem.Diagrams.Reflection.SetProof.Completion.common,
      ``ReasonProblem.Diagrams.Reflection.SetProof.Completion.model,
      ``ReasonProblem.Diagrams.Reflection.SetProof.Completion.classicalComplete,
      ``ReasonProblem.Diagrams.Reflection.SetProof.Completion.combine,
      ``ReasonProblem.Diagrams.Reflection.SetProof.Completion.closedRefutation,
      ``ReasonProblem.Diagrams.Reflection.SetProof.Completion.Specific.trueAt,
      ``ReasonProblem.Diagrams.Reflection.SetProof.Completion.Specific.fromConsistency,
      ``ReasonProblem.Diagrams.Reflection.SetProof.Completion.completeIn,
      ``ReasonProblem.Diagrams.Reflection.SetProof.Completion.consistencyIn,
      ``ReasonProblem.Diagrams.Reflection.SetProof.Completion.individually,
      ``ReasonProblem.Diagrams.Reflection.SetProof.Completion.bySearch,
      ``ReasonProblem.Diagrams.Reflection.SetProof.Naming.inaccessible,
      ``ReasonProblem.Diagrams.Reflection.SetProof.Naming.noTest,
      ``ReasonProblem.Diagrams.Reflection.SetProof.Splits.changeInput,
      ``ReasonProblem.Diagrams.Reflection.SetProof.Splits.relate,
      ``ReasonProblem.Diagrams.Reflection.SetProof.Splits.smallChoice,
      ``ReasonProblem.Diagrams.Reflection.SetProof.Splits.fromEquality,
      ``ReasonProblem.Diagrams.Reflection.SetProof.Splits.instanceAt,
      ``ReasonProblem.Diagrams.Reflection.SetProof.Splits.compareLinked,
      ``ReasonProblem.Diagrams.Reflection.SetProof.Splits.decideWith,
      ``ReasonProblem.Diagrams.Reflection.SetProof.Splits.inSlots,
      ``ReasonProblem.Diagrams.Reflection.SetProof.Splits.bindAll,
      ``ReasonProblem.Diagrams.Reflection.SetProof.Splits.justEquality,
      ``ReasonProblem.Diagrams.Reflection.SetProof.Splits.allCases,
      ``ReasonProblem.Diagrams.Reflection.SetProof.Splits.inZFC,
      ``ReasonProblem.Diagrams.Reflection.SetProof.Splits.sameConclusions,
      ``ReasonProblem.Diagrams.Reflection.SetProof.Splits.citations,
      ``ReasonProblem.Diagrams.Reflection.SetProof.Splits.readers,
      ``ReasonProblem.Diagrams.Reflection.SetProof.Splits.remove,
      ``ReasonProblem.Diagrams.Reflection.SetProof.Splits.withoutClassical,
      ``ReasonProblem.Diagrams.Reflection.SetProof.Splits.openCases,
      ``ReasonProblem.Diagrams.Reflection.SetProof.Splits.consequence,
      ``ReasonProblem.Diagrams.Reflection.SetProof.Splits.allConsistent,
      ``ReasonProblem.Diagrams.Reflection.SetProof.Splits.finiteEnough,
      ``ReasonProblem.Diagrams.Reflection.SetProof.Splits.completeness,
      ``ReasonProblem.Diagrams.Reflection.SetProof.Splits.commonModel,
      ``ReasonProblem.Diagrams.Reflection.SetProof.Splits.anyModel,
      ``ReasonProblem.Diagrams.Reflection.SetProof.Splits.compactness,
      ``ReasonProblem.Diagrams.Reflection.SetProof.Splits.passes,
      ``ReasonProblem.Diagrams.Reflection.SetProof.Splits.semantic,
      ``ReasonProblem.Diagrams.Reflection.SetProof.Splits.internally,
      ``ReasonProblem.Diagrams.Reflection.Target.SelfNames.Batch.view,
      ``ReasonProblem.Diagrams.Reflection.Target.SelfNames.Batch.atSign,
      ``ReasonProblem.Diagrams.Reflection.Target.SelfNames.OrdinaryBatch.extend,
      ``ReasonProblem.Diagrams.Reflection.Target.SelfNames.record,
      ``ReasonProblem.Diagrams.Reflection.Target.SelfNames.Faithful.read,
      ``ReasonProblem.Diagrams.Reflection.Target.SelfNames.recover,
      ``ReasonProblem.Diagrams.Reflection.Target.SelfNames.Faithful.output,
      ``ReasonProblem.Diagrams.Reflection.Target.SelfNames.Faithful.find,
      ``ReasonProblem.Diagrams.Reflection.Target.SelfNames.Reader.Run.last,
      ``ReasonProblem.Diagrams.Reflection.Target.SelfNames.Faithful.runs,
      ``ReasonProblem.Diagrams.Reflection.Target.SelfNames.Faithful.sound,
      ``ReasonProblem.Diagrams.Reflection.Target.SelfNames.Faithful.available,
      ``ReasonProblem.Diagrams.Reflection.Target.SelfNames.Reader.diagonalAt,
      ``ReasonProblem.Diagrams.Reflection.Target.SelfNames.Faithful.denied,
      ``ReasonProblem.Diagrams.Reflection.Target.SelfNames.impossible,
      ``ReasonProblem.Diagrams.Reflection.Target.SelfNames.noReader,
      ``ReasonProblem.Diagrams.Reflection.Target.SelfNames.noTable,
      ``ReasonProblem.Diagrams.Reflection.Target.SelfNames.noFormula,
      ``ReasonProblem.Diagrams.Reflection.Target.SelfNames.Spelling.literal,
      ``ReasonProblem.Diagrams.Reflection.Target.SelfNames.Spelling.sound,
      ``ReasonProblem.Diagrams.Reflection.Target.SelfNames.Spelling.noTest,
      ``ReasonProblem.Diagrams.Reflection.Target.SelfNames.noCombination,
      ``ReasonProblem.Diagrams.Reflection.Target.SelfNames.noAlternate,
      ``ReasonProblem.Diagrams.Reflection.Target.SelfNames.noAlternateTable,
      ``ReasonProblem.Diagrams.Reflection.Target.SelfNames.noCandidateReader,
      ``ReasonProblem.Diagrams.Reflection.Target.SelfNames.noInternalTest,
      ``ReasonProblem.Diagrams.Reflection.Target.SelfNames.inaccessible,
      ``ReasonProblem.Diagrams.Reflection.Target.Generation.leafInj,
      ``ReasonProblem.Diagrams.Reflection.Target.Generation.branchInj,
      ``ReasonProblem.Diagrams.Reflection.Target.Generation.System.resultFormula,
      ``ReasonProblem.Diagrams.Reflection.Target.Generation.System.Valid.produce,
      ``ReasonProblem.Diagrams.Reflection.Target.Generation.System.stepInj,
      ``ReasonProblem.Diagrams.Reflection.Target.Generation.System.Forced.reads,
      ``ReasonProblem.Diagrams.Reflection.Target.Generation.System.within,
      ``ReasonProblem.Diagrams.Reflection.Target.Generation.System.Forced.differs,
      ``ReasonProblem.Diagrams.Reflection.Target.Generation.System.notForced,
      ``ReasonProblem.Diagrams.Reflection.Target.Generation.System.notGenerated,
      ``ReasonProblem.Diagrams.Reflection.Target.Generation.System.omission,
      ``ReasonProblem.Diagrams.Reflection.Target.Generation.System.beyond,
      ``ReasonProblem.Diagrams.Reflection.Target.Generation.System.unbounded,
      ``ReasonProblem.Diagrams.Reflection.Target.Generation.System.noList,
      ``ReasonProblem.Diagrams.Reflection.Target.Generation.listedValue,
      ``ReasonProblem.Diagrams.Reflection.Target.Generation.System.readsLegal,
      ``ReasonProblem.Diagrams.Reflection.Target.Generation.System.omitted,
      ``ReasonProblem.Diagrams.Reflection.Target.Generation.legalOmission,
      ``ReasonProblem.Diagrams.Reflection.Target.Generation.noFormulaOnGroups,
      ``ReasonProblem.Diagrams.Reflection.Target.Generation.candidateOmission,
      ``ReasonProblem.Diagrams.Reflection.Target.Generation.System.newPossible,
      ``ReasonProblem.Diagrams.Reflection.Target.Generation.System.Possible.before,
      ``ReasonProblem.Diagrams.Reflection.Target.Generation.Menu.available,
      ``ReasonProblem.Diagrams.Reflection.Target.Generation.Menu.omitted,
      ``ReasonProblem.Diagrams.Reflection.Interval.Possibility.lawfulAt,
      ``ReasonProblem.Diagrams.Reflection.Interval.Possibility.linear,
      ``ReasonProblem.Diagrams.Reflection.Interval.Possibility.oneQuarter,
      ``ReasonProblem.Diagrams.Reflection.Interval.Possibility.Window.Ready.both,
      ``ReasonProblem.Diagrams.Reflection.Interval.Possibility.Move.settled,
      ``ReasonProblem.Diagrams.Reflection.Interval.Possibility.Stage.unique,
      ``ReasonProblem.Diagrams.Reflection.Interval.Possibility.Stage.nested,
      ``ReasonProblem.Diagrams.Reflection.Interval.Possibility.reaches,
      ``ReasonProblem.Diagrams.Reflection.Interval.Possibility.order,
      ``ReasonProblem.Diagrams.Reflection.Interval.Possibility.decidedAt,
      ``ReasonProblem.Diagrams.Reflection.Interval.Possibility.sync,
      ``ReasonProblem.Diagrams.Reflection.Interval.Possibility.agreement,
      ``ReasonProblem.Diagrams.Reflection.Interval.Possibility.balance,
      ``ReasonProblem.Diagrams.Reflection.Interval.Possibility.margin,
      ``ReasonProblem.Diagrams.Reflection.Interval.Possibility.robust,
      ``ReasonProblem.Diagrams.Reflection.Interval.Possibility.stable,
      ``ReasonProblem.Diagrams.Reflection.Interval.Possibility.separates,
      ``ReasonProblem.Diagrams.Reflection.Interval.Possibility.allLaws,
      ``ReasonProblem.Diagrams.Reflection.Interval.Possibility.Tree.unique,
      ``ReasonProblem.Diagrams.Reflection.Interval.Possibility.retrieves,
      ``ReasonProblem.Diagrams.Reflection.Interval.Possibility.legalReader,
      ``ReasonProblem.Diagrams.Reflection.Interval.Possibility.patterns,
      ``ReasonProblem.Diagrams.Reflection.Interval.Possibility.three,
      ``ReasonProblem.Diagrams.Reflection.Interval.Possibility.finiteRecord,
      ``ReasonProblem.Diagrams.Reflection.Interval.Possibility.finiteTests,
      ``ReasonProblem.Diagrams.Reflection.Interval.Possibility.anyTail,
      ``ReasonProblem.Diagrams.Reflection.Interval.Possibility.OnSigns.Agrees.atFormula,
      ``ReasonProblem.Diagrams.Reflection.Interval.Possibility.Tells.self,
      ``ReasonProblem.Diagrams.Reflection.Interval.Possibility.sameRequirement,
      ``ReasonProblem.Diagrams.Reflection.Interval.Possibility.required,
      ``ReasonProblem.Diagrams.Reflection.Interval.Possibility.byConsistency,
      ``ReasonProblem.Diagrams.Reflection.Interval.Possibility.fixed,
      ``ReasonProblem.Diagrams.Reflection.Interval.Possibility.exactCondition,
      ``ReasonProblem.Diagrams.Reflection.Interval.Possibility.exactAtoms,
      ``ReasonProblem.Diagrams.Reflection.Interval.Possibility.eachLaw,
      ``ReasonProblem.Diagrams.Reflection.Interval.Possibility.proofOnly,
      ``ReasonProblem.Diagrams.Reflection.Interval.Possibility.realizesBoth,
      ``ReasonProblem.Diagrams.Reflection.Interval.Possibility.bothNecessary,
      ``ReasonProblem.Diagrams.Reflection.Interval.Possibility.exactBoth,
      ``ReasonProblem.Diagrams.Reflection.Interval.Possibility.proofImpliesTruth,
      ``ReasonProblem.Diagrams.Reflection.Interval.Possibility.noContradiction,
      ``ReasonProblem.Diagrams.Reflection.Interval.Possibility.Tree.byReplies,
      ``ReasonProblem.Diagrams.Reflection.Interval.Possibility.follows,
      ``ReasonProblem.Diagrams.Reflection.Interval.Possibility.replayed,
      ``ReasonProblem.Diagrams.Reflection.Interval.Possibility.finiteReplies,
      ``ReasonProblem.Diagrams.Reflection.Interval.Possibility.legalPrompt,
      ``ReasonProblem.Diagrams.Reflection.Interval.Possibility.resultOn,
      ``ReasonProblem.Diagrams.Reflection.Interval.Possibility.Second.third,
      ``ReasonProblem.Diagrams.Reflection.Interval.Possibility.Second.answer,
      ``ReasonProblem.Diagrams.Reflection.Interval.Possibility.Second.overlong,
      ``ReasonProblem.Diagrams.Reflection.Interval.Possibility.Calculated.atLabel,
      ``ReasonProblem.Diagrams.Reflection.Interval.Possibility.Calculated.computed,
      ``ReasonProblem.Diagrams.Reflection.Interval.Possibility.Calculated.legal,
      ``ReasonProblem.Diagrams.Reflection.Interval.Possibility.Calculated.retrieves,
      ``ReasonProblem.Diagrams.Reflection.Interval.Possibility.Calculated.consult,
      ``ReasonProblem.Diagrams.Reflection.Interval.Possibility.Calculated.allowed,
      ``ReasonProblem.Diagrams.Reflection.Interval.Possibility.Calculated.retrieved,
      ``ReasonProblem.Diagrams.Reflection.Interval.Possibility.Calculated.readyAt,
      ``ReasonProblem.Diagrams.Reflection.Interval.Possibility.Calculated.onTime,
      ``ReasonProblem.Diagrams.Reflection.Interval.Possibility.Calculated.finite,
      ``ReasonProblem.Diagrams.Reflection.Interval.Possibility.Calculated.agrees,
      ``ReasonProblem.Diagrams.Reflection.Interval.Possibility.Calculated.decides,
      ``ReasonProblem.Diagrams.Reflection.Interval.Possibility.Calculated.sameRecord,
      ``ReasonProblem.Diagrams.Reflection.Interval.Possibility.Calculated.finiteVersion,
      ``ReasonProblem.Diagrams.Reflection.Target.Rearrangement.replacementAt,
      ``ReasonProblem.Diagrams.Reflection.Target.Rearrangement.Full.replaces,
      ``ReasonProblem.Diagrams.Reflection.Target.Rearrangement.Exchange.express,
      ``ReasonProblem.Diagrams.Reflection.Target.Rearrangement.Exchange.joinAt,
      ``ReasonProblem.Diagrams.Reflection.Target.Rearrangement.Exchange.subsetsAt,
      ``ReasonProblem.Diagrams.Reflection.Target.Rearrangement.Exchange.coupleInj,
      ``ReasonProblem.Diagrams.Reflection.Target.Rearrangement.Exchange.separates,
      ``ReasonProblem.Diagrams.Reflection.Target.Rearrangement.Exchange.replaces,
      ``ReasonProblem.Diagrams.Reflection.Target.Rearrangement.Exchange.orderedPair,
      ``ReasonProblem.Diagrams.Reflection.Target.Rearrangement.Exchange.collectsGraph,
      ``ReasonProblem.Diagrams.Reflection.Target.Rearrangement.Exchange.choice,
      ``ReasonProblem.Diagrams.Reflection.Target.Rearrangement.Exchange.keeps,
      ``ReasonProblem.Diagrams.Reflection.Target.Rearrangement.Full.casesAt,
      ``ReasonProblem.Diagrams.Reflection.Target.Rearrangement.Switch.twice,
      ``ReasonProblem.Diagrams.Reflection.Target.Rearrangement.ownMember,
      ``ReasonProblem.Diagrams.Reflection.Target.Rearrangement.fails,
      ``ReasonProblem.Diagrams.Reflection.Target.Rearrangement.truth,
      ``ReasonProblem.Diagrams.Reflection.Target.Rearrangement.preserve,
      ``ReasonProblem.Diagrams.Reflection.Interval.Possibility.Modification.matching,
      ``ReasonProblem.Diagrams.Reflection.Interval.Possibility.Modification.joinModel,
      ``ReasonProblem.Diagrams.Reflection.Interval.Possibility.Modification.change,
      ``ReasonProblem.Diagrams.Reflection.Interval.Possibility.Modification.afterAnyRecord,
      ``ReasonProblem.Diagrams.Reflection.Interval.Possibility.Modification.conditional,
      ``ReasonProblem.Diagrams.Reflection.Interval.Possibility.Modification.noTest,
      ``ReasonProblem.Diagrams.Reflection.Interval.Possibility.Modification.foundationReport,
      ``ReasonProblem.Diagrams.Reflection.Target.Evidence.Rule.unfoldAt,
      ``ReasonProblem.Diagrams.Reflection.Target.Evidence.Verifier.Lists.complete,
      ``ReasonProblem.Diagrams.Reflection.Target.Evidence.Verifier.Lists.sound,
      ``ReasonProblem.Diagrams.Reflection.Target.Evidence.Search.Ready.output,
      ``ReasonProblem.Diagrams.Reflection.Target.Evidence.Search.Ready.find,
      ``ReasonProblem.Diagrams.Reflection.Target.Evidence.Search.Ready.runs,
      ``ReasonProblem.Diagrams.Reflection.Target.Evidence.Search.Ready.sound,
      ``ReasonProblem.Diagrams.Reflection.Target.Evidence.Search.firstAt,
      ``ReasonProblem.Diagrams.Reflection.Target.Evidence.Search.Ready.disagree,
      ``ReasonProblem.Diagrams.Reflection.Target.Evidence.Search.noCertificates,
      ``ReasonProblem.Diagrams.Reflection.Target.Evidence.converted,
      ``ReasonProblem.Diagrams.Reflection.Target.Evidence.noVerification,
      ``ReasonProblem.Diagrams.Reflection.Target.Evidence.noFormula,
      ``ReasonProblem.Diagrams.Reflection.Target.Evidence.noCandidate,
      ``ReasonProblem.Diagrams.Reflection.Target.Evidence.Machine.readPart,
      ``ReasonProblem.Diagrams.Reflection.Target.Evidence.Machine.sameParts,
      ``ReasonProblem.Diagrams.Reflection.Target.Evidence.Machine.oneStep,
      ``ReasonProblem.Diagrams.Reflection.Target.Evidence.Machine.follows,
      ``ReasonProblem.Diagrams.Reflection.Target.Evidence.Machine.translated,
      ``ReasonProblem.Diagrams.Reflection.Target.Evidence.Machine.relative,
      ``ReasonProblem.Diagrams.Reflection.Target.Evidence.Machine.noProgram,
      ``ReasonProblem.Diagrams.Reflection.Target.Evidence.Machine.obstruction,
      ``ReasonProblem.Diagrams.Reflection.Target.Evidence.Machine.Tape.firstInput,
      ``ReasonProblem.Diagrams.Reflection.Target.Evidence.Machine.Tape.tableAt,
      ``ReasonProblem.Diagrams.Reflection.Target.Evidence.Machine.Tape.prepared,
      ``ReasonProblem.Diagrams.Reflection.Target.Evidence.Machine.Tape.simulation,
      ``ReasonProblem.Diagrams.Reflection.Target.Evidence.Machine.Tape.noTapeMachine,
      ``ReasonProblem.Diagrams.Reflection.Target.Evidence.Machine.Tape.noDevice,
      ``ReasonProblem.Diagrams.Reflection.Target.Evidence.Machine.Tape.noZFC,
      ``ReasonProblem.Diagrams.Reflection.Target.Evidence.Machine.Tape.particular,
      ``ReasonProblem.Diagrams.Reflection.Interval.Possibility.External.noRecognizer,
      ``ReasonProblem.Diagrams.Reflection.Interval.Possibility.External.outside,
      ``ReasonProblem.Diagrams.Reflection.SetProof.Completion.Revision.restores,
      ``ReasonProblem.Diagrams.Reflection.SetProof.Completion.Revision.binds,
      ``ReasonProblem.Diagrams.Reflection.SetProof.Completion.Revision.refuses,
      ``ReasonProblem.Diagrams.Reflection.SetProof.Completion.Revision.hitExactly,
      ``ReasonProblem.Diagrams.Reflection.SetProof.Completion.Revision.found,
      ``ReasonProblem.Diagrams.Reflection.SetProof.Completion.Revision.Plan.Valid.eventually,
      ``ReasonProblem.Diagrams.Reflection.SetProof.Completion.Revision.Plan.Valid.cover,
      ``ReasonProblem.Diagrams.Reflection.SetProof.Completion.Revision.Plan.gains,
      ``ReasonProblem.Diagrams.Reflection.SetProof.Completion.Revision.Plan.revisionBound,
      ``ReasonProblem.Diagrams.Reflection.SetProof.Completion.Revision.processed,
      ``ReasonProblem.Diagrams.Reflection.SetProof.Completion.Revision.reaches,
      ``ReasonProblem.Diagrams.Reflection.SetProof.Completion.Revision.valid,
      ``ReasonProblem.Diagrams.Reflection.SetProof.Completion.Revision.yesLimit,
      ``ReasonProblem.Diagrams.Reflection.SetProof.Completion.Revision.noLimit,
      ``ReasonProblem.Diagrams.Reflection.SetProof.Completion.Revision.sameQuestion,
      ``ReasonProblem.Diagrams.Reflection.SetProof.Completion.Revision.exactRelative,
      ``ReasonProblem.Diagrams.Reflection.SetProof.Completion.Revision.reports,
      ``ReasonProblem.Diagrams.Reflection.SetProof.Completion.Revision.axiomAt,
      ``ReasonProblem.Diagrams.Reflection.SetProof.Completion.Revision.quiet,
      ``ReasonProblem.Diagrams.Reflection.SetProof.Completion.Revision.protectAll,
      ``ReasonProblem.Diagrams.Reflection.SetProof.Completion.Revision.proofIff,
      ``ReasonProblem.Diagrams.Reflection.SetProof.Completion.Revision.atEveryBit,
      ``ReasonProblem.Diagrams.Reflection.SetProof.Completion.Revision.allNo,
      ``ReasonProblem.Diagrams.Reflection.SetProof.Completion.Revision.oneBit,
      ``ReasonProblem.Diagrams.Reflection.SetProof.Completion.Revision.fourthIff,
      ``ReasonProblem.Diagrams.Reflection.SetProof.Completion.Revision.arrived,
      ``ReasonProblem.Diagrams.Reflection.SetProof.Completion.Revision.selfTest,
      ``ReasonProblem.Diagrams.Reflection.Interval.Possibility.Approximate.listedBits,
      ``ReasonProblem.Diagrams.Reflection.Interval.Possibility.Approximate.addresses,
      ``ReasonProblem.Diagrams.Reflection.Interval.Possibility.Approximate.protectedPoint,
      ``ReasonProblem.Diagrams.Reflection.Interval.Possibility.Approximate.settledRecords,
      ``ReasonProblem.Diagrams.Reflection.Interval.Possibility.Approximate.eachLawful,
      ``ReasonProblem.Diagrams.Reflection.Interval.Possibility.Approximate.onlyOne,
      ``ReasonProblem.Diagrams.Reflection.Interval.Possibility.Approximate.terminal,
      ``ReasonProblem.Diagrams.Reflection.Interval.Possibility.Approximate.presence,
      ``ReasonProblem.Diagrams.Reflection.Interval.Possibility.Approximate.absence,
      ``ReasonProblem.Diagrams.Reflection.Interval.Possibility.Approximate.caseCondition,
      ``ReasonProblem.Diagrams.Reflection.Interval.Possibility.Approximate.fromTotal,
      ``ReasonProblem.Diagrams.Reflection.Interval.Possibility.Approximate.lawfulIff,
      ``ReasonProblem.Diagrams.Reflection.Interval.Possibility.Approximate.totalIff,
      ``ReasonProblem.Diagrams.Reflection.Interval.Possibility.Approximate.proofAnswers,
      ``ReasonProblem.Diagrams.Reflection.Interval.Possibility.Approximate.formulaAnswers,
      ``ReasonProblem.Diagrams.Reflection.Interval.Possibility.Approximate.forecastIff,
      ``ReasonProblem.Diagrams.Reflection.Interval.Possibility.Approximate.sameDemand,
      ``ReasonProblem.Diagrams.Reflection.Interval.Possibility.Approximate.permitted,
      ``ReasonProblem.Diagrams.Reflection.Interval.Possibility.Approximate.firstAnswer,
      ``ReasonProblem.Diagrams.Reflection.Interval.Possibility.Approximate.trialReply,
      ``ReasonProblem.Diagrams.Reflection.Interval.Possibility.Approximate.noProof,
      ``ReasonProblem.Diagrams.Reflection.Interval.Possibility.Approximate.hasProof,
      ``ReasonProblem.Diagrams.Reflection.Interval.Possibility.Approximate.conclusive,
      ``ReasonProblem.Diagrams.Reflection.Interval.Possibility.Approximate.oneComparison,
      ``ReasonProblem.Diagrams.Reflection.Interval.Possibility.Approximate.oneEquality,
      ``ReasonProblem.Diagrams.Reflection.Interval.Possibility.Approximate.relativeIff,
      ``ReasonProblem.Diagrams.Reflection.Interval.Possibility.Approximate.brackets,
      ``ReasonProblem.Diagrams.Reflection.Interval.Possibility.Approximate.twoReadings,
      ``ReasonProblem.Diagrams.Reflection.Interval.Possibility.Approximate.fixedQuestion,
      ``ReasonProblem.Diagrams.Reflection.Interval.Possibility.Approximate.challenge,
      ``ReasonProblem.Diagrams.Reflection.Henkin.Drawing.everyNumber,
      ``ReasonProblem.Diagrams.Reflection.Henkin.Drawing.Condition.induct,
      ``ReasonProblem.Diagrams.Reflection.Henkin.Drawing.Fraction.grouping,
      ``ReasonProblem.Diagrams.Reflection.Henkin.Drawing.Fraction.approach,
      ``ReasonProblem.Diagrams.Reflection.Henkin.Drawing.Fraction.opposite,
      ``ReasonProblem.Diagrams.Reflection.Henkin.Drawing.Grammar.exactRules,
      ``ReasonProblem.Diagrams.Reflection.Henkin.Drawing.Grammar.onSame,
      ``ReasonProblem.Diagrams.Reflection.Henkin.Drawing.Labels.available,
      ``ReasonProblem.Diagrams.Reflection.Henkin.Drawing.Positions.position,
      ``ReasonProblem.Diagrams.Reflection.Henkin.Drawing.Positions.coincide,
      ``ReasonProblem.Diagrams.Reflection.Henkin.Drawing.Answers.separate,
      ``ReasonProblem.Diagrams.Reflection.Henkin.Drawing.Answers.stable,
      ``ReasonProblem.Diagrams.Reflection.Henkin.Drawing.Reading.laws,
      ``ReasonProblem.Diagrams.Reflection.Henkin.Drawing.completed,
      ``ReasonProblem.Diagrams.Reflection.Henkin.Drawing.Index.fresh,
      ``ReasonProblem.Diagrams.Reflection.Henkin.Drawing.Index.uniform,
      ``ReasonProblem.Diagrams.Reflection.Henkin.Drawing.Grammar.Same.travel,
      ``ReasonProblem.Diagrams.Reflection.Henkin.Drawing.Answers.Ask.travel,
      ``ReasonProblem.Diagrams.Reflection.Henkin.Drawing.Reading.preserved,
      ``ReasonProblem.Diagrams.Reflection.Henkin.Drawing.Reading.uniform,
      ``ReasonProblem.Diagrams.Reflection.Henkin.Drawing.Answers.prescribe,
      ``ReasonProblem.Diagrams.Reflection.Henkin.Drawing.Reading.freedom,
      ``ReasonProblem.Diagrams.Reflection.Henkin.Drawing.holds,
      ``ReasonProblem.Diagrams.Reflection.Henkin.Drawing.stillSound,
      ``ReasonProblem.Diagrams.Reflection.Henkin.Drawing.Attempt.allSound,
      ``ReasonProblem.Diagrams.Reflection.Henkin.Drawing.Attempt.withCompletions,
      ``ReasonProblem.Diagrams.Reflection.SetProof.PartialImages.fromTotal,
      ``ReasonProblem.Diagrams.Reflection.SetProof.PartialImages.fromPartial,
      ``ReasonProblem.Diagrams.Reflection.SetProof.PartialImages.useInput,
      ``ReasonProblem.Diagrams.Reflection.SetProof.PartialImages.recover,
      ``ReasonProblem.Diagrams.Reflection.SetProof.PartialImages.partialAtAssignment,
      ``ReasonProblem.Diagrams.Reflection.SetProof.PartialImages.testInput,
      ``ReasonProblem.Diagrams.Reflection.SetProof.PartialImages.separationWithInput,
      ``ReasonProblem.Diagrams.Reflection.SetProof.PartialImages.separate,
      ``ReasonProblem.Diagrams.Reflection.SetProof.PartialImages.testAtAssignment,
      ``ReasonProblem.Diagrams.Reflection.SetProof.PartialImages.sameSchemes,
      ``ReasonProblem.Diagrams.Reflection.SetProof.PartialImages.testExact,
      ``ReasonProblem.Diagrams.Reflection.SetProof.PartialImages.imageExact,
      ``ReasonProblem.Diagrams.Reflection.SetProof.PartialImages.Conversion.readsClosure,
      ``ReasonProblem.Diagrams.Reflection.SetProof.PartialImages.Bundle.readMarks,
      ``ReasonProblem.Diagrams.Reflection.SetProof.PartialImages.Rewrite.before,
      ``ReasonProblem.Diagrams.Reflection.SetProof.PartialImages.prefixResult,
      ``ReasonProblem.Diagrams.Reflection.SetProof.PartialImages.Rewrite.preserves,
      ``ReasonProblem.Diagrams.Reflection.SetProof.PartialImages.toPartial,
      ``ReasonProblem.Diagrams.Reflection.SetProof.PartialImages.toTotal,
      ``ReasonProblem.Diagrams.Reflection.SetProof.PartialImages.makeExplicit,
      ``ReasonProblem.Diagrams.Reflection.SetProof.PartialImages.makeImplicit,
      ``ReasonProblem.Diagrams.Reflection.SetProof.PartialImages.oneReader,
      ``ReasonProblem.Diagrams.Reflection.SetProof.PartialImages.twoReaders,
      ``ReasonProblem.Diagrams.Reflection.SetProof.PartialImages.oneQuestion,
      ``ReasonProblem.Diagrams.Reflection.SetProof.PartialImages.twoQuestions,
      ``ReasonProblem.Diagrams.Reflection.SetProof.PartialImages.shortSource,
      ``ReasonProblem.Diagrams.Reflection.SetProof.PartialImages.shortProof,
      ``ReasonProblem.Diagrams.Reflection.SetProof.PartialImages.sameInterpretation,
      ``ReasonProblem.Diagrams.Reflection.SetProof.PartialImages.sameReading,
      ``ReasonProblem.Diagrams.Reflection.SetProof.PartialImages.shortCondition,
      ``ReasonProblem.Diagrams.Reflection.SetProof.PartialImages.ordinaryCondition,
      ``ReasonProblem.Diagrams.Extended.power_set, ``ReasonProblem.Diagrams.Extended.choice,
      ``ReasonProblem.Diagrams.Extended.finite_test, ``ReasonProblem.Diagrams.Extended.no_separation,
      ``ReasonProblem.Diagrams.Extended.successive_powers,
      ``ReasonProblem.Diagrams.Extended.collection_step,
      ``ReasonProblem.Diagrams.Extended.Internal.no_bounds_scheme] do
    unless allDeps.contains n do throwError "Membership audit omits {n}"
  logInfo m!"Checked {allDeps.toList.length} declarations used by the membership and interval proofs."

/- An empty axiom list would still allow induction on Lean's trees. Inspect
the entire dependency graph of the derivation, including private definitions.
The separate comparisons are checked in the strict core above. -/
open ReasonProblem.Structural ReasonProblem.Structural.Descriptions in
run_cmd do
  let env ← getEnv
  let mut deps : NameSet := {}
  for m in [`ReasonProblem.Logic.Structural, `ReasonProblem.Logic.Finished] do
    let some i := env.getModuleIdx? m | throwError "Missing module {m}"
    for info in env.header.moduleData[i]!.constants do
      deps := ((visitDependencies env info.name).run deps).2
  for n in deps do
    if let some (.recInfo _) := env.checked.get.find? n then
      unless [``Eq.rec, ``Or.rec, ``And.rec, ``Exists.rec, ``False.rec, ``Iff.rec].contains n do
        throwError "Unexpected recursor {n} in the derivation of structural induction"
  for n in [``solution, ``induction_iff, ``settled_iff, ``written_induction, ``legal_induction,
      ``ReasonSpace.Paper.Regroup, ``ReasonSpace.Paper.Legal] do
    unless deps.contains n do throwError "Structural induction audit omits {n}"
  let oldTerm := ((visitDependencies env ``all_terms).run {}).2
  let oldLegal := ((visitDependencies env ``paper_iff).run {}).2
  unless oldTerm.contains ``ReasonSpace.Term.rec &&
      oldLegal.contains ``ReasonSpace.Paper.Legal.rec do
    throwError "Recheck the use of induction in the reverse comparisons"

/- The meaning on participants must be defined before transporting
it to the arithmetic model. Even our own Count is excluded here. -/
set_option maxHeartbeats 3000000 in
open ReasonProblem in
run_cmd do
  let env ← getEnv
  let deps := ((visitDependencies env ``Ground.Sentence).run {}).2
  for n in deps do
    if (`ReasonProblem.Current).isPrefixOf (privateToUserName n) then
      throwError "Interpreted the language using {n}"
  for n in [``Written.Claim.trueAt, ``Written.Expr.read, ``Questions.Writing,
      ``Questions.Mode.asks, ``Questions.Mode.holds, ``Questions.Mode.interprets] do
    if deps.contains n then throwError "Interpreted the language using {n}"
  for n in [``ReasonSpace.Term, ``ReasonSpace.Paper.Legal, ``ReasonSpace.Paper.Regroup,
      ``Numerals.Numeral, ``Numerals.add, ``Numerals.mul, ``Inscription.spell,
      ``Questions.marks, ``Ground.Number, ``Ground.Question, ``Ground.Build,
      ``Ground.arithmetic, ``Ground.Applies] do
    unless deps.contains n do throwError "Participant definition omits {n}"
  let stage := ((visitDependencies env ``Presence.from_nothing).run {}).2
  for n in [``ReasonSpace.Paper.Laws.continues, ``Start.from_any, ``Inscription.read_iff,
      ``Inscription.Second.exactly, ``Questions.Layout.receives, ``Questions.Mode.compiled,
      ``Questions.Proof.sound, ``Ground.meaning, ``Ground.represents, ``Ground.boundary,
      ``Presence.classify, ``Presence.exact_roles, ``Ground.after_pair,
      ``Questions.Satisfaction.independent, ``Questions.Ink.shiftProof] do
    unless stage.contains n do throwError "Construction from the empty stage omits {n}"

/- The comparison with the existing computation paper must go through
its literal controller, never through the implementation on a board. -/
set_option maxHeartbeats 3000000 in
run_cmd do
  let env ← getEnv
  let deps := ((visitDependencies env ``ReasonProblem.Machine.on_three).run {}).2
  for name in [``ReasonSpace.Paper.Display.History, ``ReasonComputation.Stored,
      ``ReasonComputation.Pop, ``ReasonComputation.Push, ``ReasonComputation.Ready] do
    if deps.contains name then throwError "The three-individual comparison imports {name}"
  unless deps.contains ``ReasonComputation.universal &&
      deps.contains ``ReasonProblem.Inscription.Stack.top do
    throwError "The comparison must use both the existing controller and the new read rule"
  let both := ((visitDependencies env ``ReasonProblem.Implementation.exact).run {}).2
  for name in [``ReasonSpace.Paper.Display.History, ``ReasonComputation.Stored,
      ``ReasonComputation.Pop, ``ReasonComputation.Push, ``ReasonComputation.Ready] do
    if both.contains name then throwError "The certificate comparison imports {name}"
  for name in [``ReasonComputation.fixed_table, ``ReasonProblem.Inscription.Stack.top,
      ``ReasonProblem.Interpret.Recursive.writes, ``ReasonProblem.Interpret.Recursive.can_run,
      ``ReasonProblem.FirstSuccess.exampleAt] do
    unless both.contains name do throwError "The certificate comparison omits {name}"

/- Check the actual route through both proof readers and a single
machine with constant initial marks. The example supplies the premises. -/
set_option maxHeartbeats 4000000 in
open ReasonProblem in
run_cmd do
  let env ← getEnv
  let deps := ((visitDependencies env ``Implementation.from_any_universe).run {}).2
  for n in [``Start.from_any, ``Implementation.single, ``Implementation.from_direct,
      ``Implementation.from_classical, ``Reading.works, ``Written.ClassicalProof.Parse.works,
      ``Inscription.opened, ``Inscription.atStart_iff, ``Formation.extra,
      ``Implementation.same_input, ``Implementation.same_output, ``Simulate.Marks.read_print,
      ``Inscription.Stack.unwind_iff, ``Simulate.Certificate.unique_first,
      ``Simulate.interpreter, ``ReasonComputation.fixed_table, ``Inscription.Stack.top] do
    unless deps.contains n do throwError "The proof execution check omits {n}"
  let common := ((visitDependencies env ``Implementation.one_device).run {}).2
  for n in [``Implementation.single, ``Implementation.checked_direct,
      ``Implementation.checked_classical, ``Ground.meets, ``Presence.at_stage,
      ``Presence.classify, ``Implementation.both, ``Implementation.whole_list,
      ``Implementation.predicts, ``ReasonComputation.fixed_table] do
    unless common.contains n do throwError "The common implementation omits {n}"

open ReasonProblem in
run_cmd do
  for i in [0:101] do
    let n := Current.encode i
    unless Current.standard (Simulate.Marks.read (Simulate.Marks.print n)) == i do
      throwError "Failed to recover the output at {i}"
    let some k := Formation.tally (Formation.row n) | throwError "Rejected the tally at {i}"
    unless Current.standard k == i do throwError "Wrong numeral at {i}"
  unless (Formation.tally [false,true,false]).isNone do throwError "Accepted a non-numeral"

/- These comparisons are tests outside the proofs. The operative inputs
and outputs of every tested program are Collection descriptions. -/
open ReasonProblem ReasonProblem.Script ReasonProblem.Written.ClassicalProof in
run_cmd do
  let some c := Parse.compile sample baseMarks
    | throwError "Rejected the classical proof of the two replies"
  for n in [0:9] do
    let actual := Numerals.number (content (run c (.num (Current.encode n))).1).val
    unless actual == (if n == 0 then 1 else 0) do
      throwError "Incorrect extracted classical reply at {n}"
  logInfo m!"Checked {baseMarks.length} classical proof marks and ran the extracted test."

open ReasonProblem ReasonProblem.Script ReasonProblem.Written ReasonProblem.Written.Examples in
run_cmd do
  for i in [0:101] do
    let read (p : Code .num .num) :=
      Numerals.number (content (run p (.num (Current.encode i))).1).val
    unless read halve == i / 2 && read evenOrOdd == i % 2 &&
        read (decideFor isBaseProof) == (if i == 0 then 1 else 0) do
      throwError "Wrong answer from the extracted program at {i}"
  logInfo "Compared three extracted programs with 101 conventional inputs each."

open ReasonProblem ReasonProblem.Script ReasonProblem.Reading ReasonProblem.Written
  ReasonProblem.Written.Examples in
run_cmd do
  let w := pack (record closed halfProof.discharge)
  unless test (write closed (.all (.witness half))) w do
    throwError "The written halving proof was rejected"
  let some c := extract half w | throwError "No program for the written halving proof"
  for n in [0,1,2,3,5,8,13] do
    let got := Numerals.number (content (run c (.num (Current.encode n))).1).val
    unless got == n / 2 do throwError "Wrong result after reading the written proof at {n}"
  logInfo m!"Read the halving proof from {w.length} marks, extracted and ran it."

/- Small execution tests. The general theorems do not use this comparison. -/
open ReasonProblem ReasonProblem.Script ReasonProblem.Instructions
  ReasonProblem.Written ReasonProblem.BoundedQuestion in
run_cmd do
  let even : Form (Option Empty) := .existsLt (.step (.var none))
    (.equal (.var (some none)) (.add (.var none) (.var none)))
  let read (p : Code .num .num) (n : Nat) :=
    Numerals.number (content (run p (.num (Current.encode n))).1).val
  let power := (allSelections (use .num)).code
  let halves := (Selection.byWitness Examples.halfProof).code
  let keepZero := (Selection.byDecision Examples.isBaseProof).code
  for n in [0:16] do
    unless read (filterBy even).code n == (n &&& 5) && read keepZero n == n % 2 do
      throwError "Incorrect finite selection on {n}"
  for (n,b) in [(0,1),(1,3),(2,5),(3,15),(4,17),(5,51)] do
    unless read power n == b do throwError "Incorrect power operation at {n}"
  for (n,b) in [(0,0),(1,2),(2,4),(3,6),(4,4096)] do
    unless read halves n == b do throwError "Incorrect graph of halving for {n}"
  logInfo "Ran bounded formulas, proof-directed selection, power and graphs."

open ReasonProblem ReasonProblem.Script ReasonProblem.Current
  ReasonProblem.BinaryRule ReasonProblem.Quantify in
run_cmd do
  let inspect (c : Code .num .num) :=
    Numerals.number (content (run c (.num zero)).1).val
  let p := ordinary indirect
  let answer : Question := .ask (.fill .right (.step .base))
  unless inspect (modulus p) == 3 && inspect (leastProgram p).code == 2 do
    throwError "Expected upper bound 3 and least prefix length 2"
  unless inspect (values p).code == 3 &&
      Numerals.number (atInput p zero (row (content (run (maximize p).code (.num zero)).1))).val == 1 do
    throwError "Expected exactly 0 and 1, with an input attaining 1"
  unless Numerals.number (execute (.someRule answer) zero blank).val == 1 &&
      Numerals.number (execute (.eachRule answer) zero blank).val == 0 do
    throwError "Expected some, but not all, binary rules to say yes at zero"
  logInfo "Verified a strict improvement in the prefix bound, range, maximizer and two quantifiers."

open ReasonProblem ReasonProblem.Current ReasonProblem.Script
  ReasonProblem.Measure ReasonProblem.Measure.Name in
run_cmd do
  let read (x : Count) := Numerals.number x.val
  for n in [0:2] do
    let b := rootTwo.output (encode n)
    let p := read b.low.num
    let q := read b.low.den
    let r := read b.high.num
    let t := read b.high.den
    unless p*p < 2*q*q && 2*t*t < r*r && (r*q - p*t)*(n+1) ≤ q*t do
      throwError "Expected a bracket for the square root of two at {n}"
  logInfo "Ran the square root program and checked both brackets by squaring."

open ReasonProblem ReasonProblem.Current ReasonProblem.Script
  ReasonProblem.Measure ReasonProblem.Measure.Optimize in
run_cmd do
  let trial : Trial := ⟨.fill .right .base,.base⟩
  let a := content (run trial.maximize.code (.num zero)).1
  let q := ratio (content (run trial.maximum.code (.num zero)).1)
  unless Selection.member zero a && Numerals.number q.num.val == 1 &&
      Numerals.number q.den.val == 1 do
    throwError "Expected a row saying yes at zero, scoring one"
  logInfo "Ran the maximizer for a ratio and checked the winning row."

open ReasonProblem ReasonProblem.Current ReasonProblem.Script
  ReasonProblem.Instructions ReasonProblem.Simulate in
run_cmd do
  let p : Code .num .num := .step .use
  let c := write p
  let x := encode 3
  let prog := (evaluate (use .num) (value .num c) (value .num x)).code
  for (depth,expected) in [(0,0),(1,0),(2,5),(3,5)] do
    let got := content (run prog (.num (encode depth))).1
    unless Numerals.number got.val == expected do
      throwError "The bounded interpreter disagrees at depth {depth}"
  logInfo "Simulated successor on 3 at four depths, with pending and completed results."

/- Measure the expanded syntax in the external test runner. No test
counter is available to the descriptions or their correctness proofs. -/
namespace FormulaSize
open ReasonProblem ReasonProblem.Written ReasonProblem.Describe ReasonProblem.Script
private def lengthE {V : Type} : Expr V → Nat
 | .var _ => 1
 | .base => 1
 | .step a => lengthE a + 1
 | .add a b | .mul a b => 1 + lengthE a + lengthE b

private def lengthP : {V : Type} → {s : Kind} → Claim Closed V s → Nat
 | _,_,.empty => 1
 | _,_,.test i _ => Empty.elim i
 | _,_,.eq a b => 1 + lengthE a + lengthE b
 | _,_,.both p q | _,_,.either p q | _,_,.give p q => 1 + lengthP p + lengthP q
 | _,_,.all p | _,_,.witness p => lengthP p + 1

run_cmd do
  let execution := lengthP Execution.universal.text
  let question := lengthP Question.formula.text
  logInfo m!"Expanded the arithmetic formulas. Execution has {execution} nodes, occurrence {question}."

end FormulaSize

open ReasonProblem ReasonProblem.Current ReasonProblem.Script ReasonProblem.Measure in
run_cmd do
  let inconsistent : Raw := .pair (.pair .use .base) (.pair .use .base)
  let n := next zero
  let tooWide : Raw := .pair (.pair .base .base) (.pair (.step .base) .base)
  let original : Raw := .pair (.pair (.step .base) .base) (.pair (.step .base) .base)
  let check (i : Count) (b : Band) (v : Nat) :=
    Current.standard b.low.num == v && Current.standard b.high.num == v &&
    Current.standard b.low.tail == 0 && Current.standard b.high.tail == 0 &&
    Measure.inspect b b i
  unless !(Measure.inspect (decode inconsistent n) (decode inconsistent zero) n) &&
      !(Measure.inspect (decode tooWide n) (decode tooWide n) n) do
    throwError "Expected two kinds of invalid reply"
  for i in [0:4] do
    let k := Current.encode i
    let b := (Repair.correct tooWide).output k
    unless check k ((Repair.correct inconsistent).output k) 0 &&
        check k ((Repair.correct original).output k) 1 &&
        (if i == 0 then Current.standard b.high.num == 1 else check k b 0) do
      throwError "Failed to correct a proposed name at {i}"
  logInfo "Retained a valid rule and corrected both a disagreement and an error in width."

open ReasonProblem ReasonProblem.Current ReasonProblem.Written
  ReasonProblem.Questions ReasonProblem.Questions.Ink in
run_cmd do
  let on := Questions.write ⟨_,.eq (.var none) (.step .base)⟩
  let req : Layout.Request := ⟨_,_,.add (next zero) .nil,.add on .nil,shift⟩
  let bad : Layout.Request := ⟨_,_,.nil,.nil,forbidden⟩
  let some x := Layout.assemble req.marks | throwError "Rejected P(x+1)"
  let want := Questions.write ⟨_,.eq (.add (.var none) (.step .base)) (.step .base)⟩
  unless x.val == want.val && (Layout.assemble bad.marks).isNone do
    throwError "Comprehension assembly or scope test failed"
  for mode in [Mode.direct, Mode.translated] do
    let d := shiftProof mode
    let g := statement (.every (.all shift.comprehension))
    let p := certificate d.proof
    unless Ink.test mode g p && !(Ink.test mode (statement .empty) p) do
      throwError "Proof inscription accepted for the wrong conclusion"
    let rule := Reading.pack (Ink.record Reading.closed Reading.closed Ink.remove)
    let goal := statement (.give (Form.empty : Form Empty Empty).deny.deny .empty)
    let permitted := match mode with | .direct => false | .translated => true
    unless Ink.test mode goal rule == permitted do
      throwError "Wrong reading of double negation elimination"
  logInfo "Assembled P(x+1), rejected predicate binding and checked proofs in both calculi."

open ReasonProblem ReasonProblem.Rewriting ReasonSpace.Term in
run_cmd do
  let left := joint (joint A B) (joint A C)
  let right := joint A (joint B C)
  unless equivalent left right && !(legal (joint left right)) &&
      legal (normalize (joint left right)) && !ask A B (joint A B) && ask A B (joint A C) do
    throwError "Regrouping or participation test failed"
  let some n := read (joint (joint B A) A) | throwError "Missed two"
  unless Current.standard n == 2 && (read (joint B B)).isNone &&
      (read (joint B (joint A B))).isNone do
    throwError "Failed to distinguish a numeral, a forbidden pairing and a non-numeral"
  logInfo "Checked distinct spellings, normalized a forbidden instruction and read two."

open ReasonProblem ReasonProblem.Prediction ReasonProblem.Rewriting ReasonSpace.Term in
run_cmd do
  let examples := [(A,C,B,2),(A,B,C,1),(A,B,joint A B,0),
    (A,C,joint A B,1),(A,joint A B,C,2),(B,C,joint A A,0),
    (A,joint B C,joint C B,0),
    (joint C (joint A B),joint C A,joint C B,2),
    (joint C (joint A B),joint C B,joint C A,2)]
  for (p,x,y,want) in examples do
    let z := Script.content (Script.run predict.code (input p x y)).1
    unless Current.standard z == want do
      throwError "Prediction returned {Current.standard z}, expected {want}"
  let k := stage A B C
  let y := Script.content (Script.run trial.code (.num k)).1
  unless Current.standard k == 21 && Current.standard y == 1 do throwError "Indexed prediction failed"
  logInfo "Ran the predictor on individuals, a tie and three forbidden questions."

/- Small, independent checks of the normal form and both readers.
For depth at most three, eighths are exact. The general argument
uses the regrouping equations, with no coordinates or depth bound. -/
open ReasonSpace ReasonSpace.Term ReasonProblem ReasonProblem.Ground in
run_cmd do
  let leaves : List (Term Bool) := [.point false,.point true]
  let mut terms := leaves
  for _ in [0:3] do
    terms := leaves ++ terms.flatMap (fun x => terms.map (joint x))
  let eighths := fun (t : Term Bool) =>
    t.eval (fun i j : Nat => (i + j) / 2) (fun i => if i then 8 else 0)
  unless terms.length == 1446 do throwError "Incomplete normal form test"
  for t in terms do
    let u := Normal.term false true (Normal.form id t)
    unless eighths t == eighths u do throwError "Invalid regrouping"
  let a := point false
  let b := point true
  let x := joint (joint (joint b a) a) a
  let some n := Rewriting.accepts false true x | throwError "No numeral at three"
  let some q := recognize false true x | throwError "No question at three"
  unless Current.standard n == 3 && Questions.marks q == Questions.marks never do
    throwError "Incorrect reading of the shared participant"
  let invalid := joint x x
  unless (recognize false true invalid).isNone && (Rewriting.accepts false true invalid).isNone &&
      (recognize false true (joint a b)).isNone && (recognize false true b).isNone &&
      (decode (true :: Questions.marks never)).isNone do
    throwError "Accepted a forbidden pairing, missing question or malformed writing"
  let foreign := joint (point (none : Option Bool)) (joint (point (some false))
      (joint (point (some true)) (point (some false))))
  unless (recognize (some false) (some true) foreign).isNone do
    throwError "Accepted a foreign label as part of a question"
  let some yes := checkAfterPair (false :: Questions.marks always)
    | throwError "Rejected a well-formed question"
  unless Questions.marks yes == Questions.marks always do throwError "Changed the question"
  logInfo m!"Checked {terms.length} groupings, the two readings of three and invalid spellings."

/- A finite reader is audited with the core. The surrounding existence
proof must supply all domain and Stability checks. It must not recover
the systems by calling forward representation or via arbitrary cuts. -/
open ReasonProblem.Possibility in
set_option maxHeartbeats 4000000 in
run_cmd do
  let env ← getEnv
  let deps := ((visitDependencies env ``recovered).run {}).2
  for n in [``Reader.walk,``stable,``separation,``from_drawing,``fixed,
            ``margin,``excluded,``threshold,``ReasonSpace.Paper.converse] do
    unless deps.contains n do throwError "Missing step in the three-label reading proof {n}"
  for n in [``ReasonSpace.Paper.Laws.representation,``ReasonProblem.Numbers.real_line,
      ``ReasonProblem.HF.Pattern,``ReasonProblem.HF.all_patterns] do
    if deps.contains n then throwError "Unexpected route to possible answers through {n}"
  for name in [``trial,``settles,``margin,``check] do
    let d := ((visitDependencies env name).run {}).2
    if d.contains ``Real then throwError "Real number in rational comparison {name}"
  let p := ((visitDependencies env ``realizes_patterns).run {}).2
  for n in [``retrieve,``initial_preference,``stable] do
    unless p.contains n do throwError "Missing step for supplied patterns {n}"
  for n in [``pattern,``answers,``realizes_all] do
    if p.contains n then throwError "Supplied patterns depend on predicate conversion {n}"
  let r := ((visitDependencies env ``logical_consequences).run {}).2
  for n in [``realizes_all,``realizes_patterns,``Representation.all_iff,
      ``Representation.excluded_middle,``Representation.selection,``ReasonProblem.Current.zero] do
    unless r.contains n do throwError "Missing logical step in Theorem 1 application {n}"
  let t := ((visitDependencies env ``Sentences.truth_clause).run {}).2
  for n in [``Sentences.interpret,``ReasonProblem.Ground.Build,``Reader.read,
      ``ReasonProblem.Questions.Satisfaction.fails,
      ``ReasonProblem.Questions.Satisfaction.independent,``retrieve] do
    unless t.contains n do throwError "Missing dependency in predicate comparison {n}"

/- The trial programs and bounded cases on finite rows are strict.
The comparison with possible systems must use the actual reader and
the finite search, without converting unrestricted predicates. -/
open ReasonProblem ReasonProblem.Possibility in
set_option maxHeartbeats 4000000 in
run_cmd do
  let env ← getEnv
  let trial := ((visitDependencies env ``Symbolic.forced_iff_recorded).run {}).2
  for n in [``Writing.written,``Writing.program,``Symbolic.reads_row,``retrieve,``Script.run] do
    unless trial.contains n do throwError "Missing step in the two written trials {n}"
  let mut bound : NameSet := {}
  for t in [``Symbolic.bounded_cases,``Symbolic.witness,``Symbolic.written_definition] do
    bound := ((visitDependencies env t).run bound).2
  for n in [``Writing.cases_on_rows,``Quantify.finite_include,``BinaryRule.finite_witness,
      ``Quantify.gives_row,``Script.run,``Arity.as_run,``Arity.problem_ok,``Symbolic.decides,
      ``Symbolic.comprehension,``Symbolic.includes,``Symbolic.reads_row,``realizes_patterns] do
    unless bound.contains n do throwError "Missing step in the bounded comparison {n}"
  let counter := ((visitDependencies env ``Symbolic.omitted).run {}).2
  for n in [``Possibility.pattern,``realizes_all,``logical_consequences,``Quantify.allPatterns] do
    if trial.contains n || bound.contains n || counter.contains n then
      throwError "Unexpected unrestricted predicate dependency {n}"

open ReasonProblem ReasonProblem.Possibility ReasonProblem.Current
  ReasonProblem.Script ReasonProblem.Quantify ReasonProblem.BinaryRule in
set_option maxHeartbeats 4000000 in
run_cmd do
  let mut checks : Nat := 0
  for d in [0:8] do
    for y in [0:8] do
      for i in [0:3] do
        if d.testBit i then continue
        for b in [false,true] do
          let a := Writing.write b (encode d) (encode y) (encode i)
          unless standard a == ((d &&& y) + (if b then 2^i else 0)) do
            throwError "Wrong trial for d={d}, y={y}, i={i}, b={b}"
          checks := checks + 1
  -- The new row occupies the odd positions, starting at one.
  let q : Question := .ask (.fill .right (.step .base))
  let yes := content (run (choose q) (input zero blank)).1
  let no := content (run (choose (.deny q)) (input zero blank)).1
  unless ReasonProblem.Selection.member zero yes && !ReasonProblem.Selection.member zero no do
    throwError "The two existential witnesses should disagree at zero"
  logInfo m!"Ran {checks} trials and found witnesses for opposite answers at zero."

/- Exercise the finite reader against the rational examples, independently
of the semantic predicate that assigns a system to a complete pattern. -/
open ReasonSpace ReasonProblem ReasonProblem.Possibility in
run_cmd do
  let atB (t : Term Bool) := t.eval half (fun b => if b then (1:ℚ) else 0)
  for index in [0:16] do
    let p : Replies := fun i => index.testBit i
    let r := trial p 4
    for n in [0:4] do
      let z := Reader.walk (fun t => decide (atB t < r)) (Current.encode n).val
        (Reader.beginAt false true)
      unless z.1 == p n && z.2.length == 2*n + 1 do
        throwError "Reading failed for pattern {index} at position {n}"
  logInfo "Read all four positions in each of the sixteen four-answer examples."

/- Ordinary comparison of computability on a finite record.
Check the chain from the space theorem through exact sign decisions,
adaptive execution and diagonalization, plus the fixed table. -/
open ReasonProblem.FiniteRecord in
set_option maxHeartbeats 8000000 in
run_cmd do
  let env ← getEnv
  let core := ((visitDependencies env ``no_record).run {}).2
  for name in [``ReasonSpace.Paper.certificate,``ReasonSpace.Paper.Laws.representation,
      ``isolate,``grid_iff,``Form.error,``Presented.ties,``Presented.check,``Computable.find,
      ``preserve,``Program.enumerable,``ReasonProblem.Interpret.Recursive.occurrence,
      ``ReasonProblem.Numbering.Truth.no_test,``ReasonProblem.Numbering.Truth.no_negative_truth] do
    unless core.contains name do throwError "Missing step in the finite record proof {name}"
  let read := ((visitDependencies env ``possible_but_unforced).run {}).2
  for name in [``Walking.simulate,``Walking.actual_reader,``Answerable.uniform,``completion,
      ``ReasonProblem.Possibility.Sentences.possible,``ReasonProblem.Possibility.Reader.walk] do
    unless read.contains name do throwError "Missing actual reader dependency {name}"
  let device := ((visitDependencies env ``ReasonProblem.FiniteRecord.table).run {}).2
  for name in [``ReasonProblem.Implementation.single,``ReasonProblem.Interpret.Recursive.total_graph,
      ``ReasonProblem.Implementation.Device.exactly] do
    unless device.contains name do throwError "Missing implementation dependency {name}"

/- Both readers are strict instructions. Force the bounds to pass
through interpolation, legality, all positions and arbitrary questions. -/
open ReasonProblem.Freedom in
set_option maxHeartbeats 5500000 in
run_cmd do
  let env ← getEnv
  let both := ((visitDependencies env ``together).run {}).2
  for name in [``fixed,``three,``exact_ratio,``same,``threshold,``At.ok,
      ``ReasonSpace.Paper.valid_iff_legal,``realize,``all_digits,
      ``Read.walk,``Read.batch,``Read.reconstruct,``constant_side,``lower,
      ``counts_exactly,``unlike,``batch_lower,``ReasonSpace.Paper.Laws.representation] do
    unless both.contains name do throwError "Missing step in the two-completion proof {name}"
  let late := ((visitDependencies env ``ReasonProblem.Freedom.bounded).run {}).2
  for name in [``ReasonProblem.Possibility.BoundedRuns.uniform,
      ``ReasonSpace.Paper.distance_mix,``ReasonProblem.Freedom.late] do
    unless late.contains name do throwError "Missing Stability step {name}"
  let real := ((visitDependencies env ``ReasonProblem.Freedom.possible).run {}).2
  for name in [``ReasonProblem.FiniteRecord.completion,``Simulation.computed_digits,
      ``Read.walk,``realize] do
    unless real.contains name do throwError "Missing dependency of finite extensions {name}"

/- Run the adaptive and single-batch instructions on the same examples,
including exact ties. -/
open ReasonSpace ReasonProblem ReasonProblem.Freedom ReasonProblem.Possibility in
run_cmd do
  let w := Reader.beginAt false true
  let place (t : Term Bool) := t.eval half (fun b => if b then (1:ℚ) else 0)
  for i in [0:65] do
    let ask (t : Term Bool) := decide (place t < (i:ℚ) / 64)
    for n in [0:5] do
      let term := (Current.encode n).val
      let a := Read.walk ask term w
      let qs := Read.batch term w
      let b := Read.select term (qs.map ask)
      unless a.1 == b.1 && b.2.isEmpty && a.2.length == n+1 && qs.length+1 == 2^(n+1) do
        throwError "Failed reader test at {i}/64 and position {n}"
  logInfo "Compared adaptive and batch readings at 65 ratios and five positions."

/- Completeness as a law of answers and the algebra of rational
sequences must work before any appeal to the ordinary real line.
The separate realization step must actually supply a lawful system. -/
open ReasonProblem.Continuum in
set_option maxHeartbeats 8000000 in
run_cmd do
  let env ← getEnv
  let mut plain : NameSet := {}
  for root in [``Order.least,``cross,``found,``sample_spec,``ordered_field,``complete_order,
      ``archimedean,``converges,``increasing,``crossing] do
    plain := ((visitDependencies env root).run plain).2
  for n in [``Real,``ReasonProblem.Numbers.real_line,``ordinary] do
    if plain.contains n then throwError "External real line in the proof of analysis {n}"
  for n in [``Order.valid,``Scan.stop,``Scan.crossed,``enough,``draws_together,
      ``same_seq,``CauSeq.Completion.Cauchy.field,``ceiling_spec] do
    unless plain.contains n do throwError "Missing rational step {n}"
  let actual := ((visitDependencies env ``ReasonProblem.Continuum.complete).run {}).2
  for n in [``Order.least,``Request.unique,``ReasonProblem.Possibility.answers,
      ``ReasonProblem.Possibility.stable,``ReasonProblem.Possibility.Reader.walk] do
    unless actual.contains n do throwError "Missing realization step {n}"
  let direct := ((visitDependencies env ``possible_iff).run {}).2
  for n in [``two,``reversed,``threshold,``neighborhood,``ReasonProblem.Decision.necessary,
      ``ReasonProblem.Possibility.finite_record,``carries_out,``Request.transform,``affine_read] do
    unless direct.contains n do throwError "Missing exact arithmetic step {n}"
  for n in [``ReasonSpace.Paper.Laws.representation,``ReasonProblem.Numbers.real_line,``ordinary] do
    if actual.contains n || direct.contains n then throwError "Unexpected real comparison {n}"

open ReasonProblem.Continuum ReasonProblem.Current in
run_cmd do
  let one : Request := ⟨next zero,zero,zero⟩
  let minus : Request := ⟨zero,next zero,zero⟩
  let origin : Request := ⟨zero,zero,zero⟩
  let read := fun i => decide (standard i = standard minus.address)
  let d := Scan.start read zero
  unless !d && Scan.stop read d zero zero && minus.test origin && origin.test one &&
      !origin.test origin && !one.test minus do
    throwError "Failed the bracket at the origin"
  let p := Request.compile one one
  let got := ReasonProblem.Script.eval p.code (zero,zero,zero)
  unless standard got == standard minus.address do
    throwError "Wrong address for zero minus one"
  logInfo "Scanned the zero endpoint and ran the compiled affine request."

/- A task table is fixed across all inputs. Check the two actual
executions as well as necessity for arbitrary comparison strategies. -/
open ReasonProblem.Higher in
set_option maxHeartbeats 8000000 in
run_cmd do
  let env ← getEnv
  let flag := ((visitDependencies env ``unequal).run {}).2
  for n in [``recognition,``decision,``classification,``recognizes,``Loop.run,``cell,
      ``finite_bundle,``observable_run,``Expand.exact_run,``Expand.reads,
      ``ReasonProblem.Possibility.never_alone,``ReasonProblem.Possibility.Reader.walk] do
    unless flag.contains n do throwError "Missing recognition step {n}"
  let number := ((visitDependencies env ``any_strategy).run {}).2
  for n in [``unavoidable,``approximation,``Trial.first_hit,``Trial.checks,
      ``Trial.returns_output,``Loop.parts_key,``Loop.tryAt,``outputs,``certifies,``can_approximate] do
    unless number.contains n do throwError "Missing approximation step {n}"
  let negative := ((visitDependencies env ``missed_functions).run {}).2
  for n in [``Diagonal.omitted,``separated,``ReasonProblem.Continuum.complete_order] do
    unless negative.contains n do throwError "Missing function diagonal step {n}"
  if negative.contains ``Real then throwError "Conventional real numbers in the diagonal"
  let full := ((visitDependencies env ``prescribed).run {}).2
  for n in [``ReasonProblem.Freedom.sequence_size,``Diagonal.omitted] do
    unless full.contains n do throwError "Missing classification of inputs {n}"

open ReasonProblem.Current ReasonProblem.Higher ReasonProblem.Selection in
run_cmd do
  let i := zero
  let a := Loop.initial
  let k := Loop.table (Loop.slot (front false i) a)
  let read (n : Count) := decide (standard n = standard k)
  unless !Loop.consult read (front true i) a && Loop.consult read (front false i) a do
    throwError "Confused the two rows on the empty observation"
  for j in [0:5] do
    let r := encode j
    let z := key r (next r)
    let o := Loop.advance (fun _ => true) a
    unless standard o.position == 1 && standard o.seen == 1 &&
        standard (Loop.parts z).1 == j && standard (Loop.depth z) == j+1 do
      throwError "Failed to advance the trial state or read a proposed length"
  logInfo "Tested both rows, a first observation and five trial indices."

/- The positive row uses the strict instruction set. Check the
interpretation on lawful systems in both directions, including the
separation proof, the Stability test and the nonunique domains. -/
open ReasonProblem.Quantifiers in
set_option maxHeartbeats 11000000 in
run_cmd do
  let env ← getEnv
  let proof := ((visitDependencies env ``ReasonProblem.Quantifiers.ordinary).run {}).2
  for n in [``Execution.execution,``Row.run,``Execution.halts,``Execution.positive,
      ``ReasonProblem.Higher.Expand.exact_run,
      ``ReasonProblem.Possibility.Reader.walk,``two_sides,``separation,``Separation.simultaneous,
      ``Separation.refine_part,``Separation.agree,``both_sides,``listable,``across,``range_test,
      ``admitted,``ReasonProblem.Possibility.consistent_iff,``ReasonProblem.Possibility.recovered,
      ``ReasonProblem.Possibility.evidence] do
    unless proof.contains n do throwError "Missing step in the two-sided interpretation {n}"
  let hierarchy := ((visitDependencies env ``characterization).run {}).2
  for n in [``prescriptions,``ReasonProblem.Freedom.together,``ReasonProblem.Decision.replay,
      ``diagonal_lower,``diagonal_denial,``diagonal_at,``describes,``jointly,``trivial_domain,
      ``ReasonProblem.Higher.unique_answer,``ReasonProblem.Higher.criterion] do
    unless hierarchy.contains n do throwError "Missing step in the hierarchy on completions {n}"
  let unbounded := ((visitDependencies env ``unbounded_union).run {}).2
  for n in [``part_at,``beyond_all,``exclusive,``universal,``level_one,``ReasonProblem.Quantifiers.joint] do
    unless unbounded.contains n do throwError "Missing step in the unbounded disjunction {n}"
  let table := ((visitDependencies env ``transformation).run {}).2
  for n in [``Rows.finite,``Rows.entry,``Rows.corresponds,``ReasonProblem.Quantifiers.reading,
      ``read_at_first,``ReasonProblem.Quantifiers.impossible,``ReasonProblem.Possibility.finite_record,
      ``ReasonProblem.Possibility.recovered] do
    unless table.contains n do throwError "Missing reduction to the marked beginnings {n}"

open ReasonProblem.Current ReasonProblem.Higher ReasonProblem.Quantifiers.Row in
run_cmd do
  let i := encode 2
  let initial := begin i
  let .inr (a,k) := run initial | throwError "Row stopped before the initial test"
  unless standard a == standard (Loop.table (Loop.slot i Loop.initial)) do
    throwError "Incorrect initial row address"
  let .inl true := run (k true) | throwError "Missed a marked empty beginning"
  let .inr (j,g) := run (k false) | throwError "Rejected an unmarked beginning"
  unless standard j == standard (Loop.data zero) do
    throwError "Read the wrong first position"
  for bit in [false,true] do
    let .inr (b,h) := run (g bit) | throwError "Skipped the first nonempty beginning"
    let s := Loop.advance (fun _ => bit) Loop.initial
    unless standard b == standard (Loop.table (Loop.slot i s)) do
      throwError "Incorrect address for the first nonempty beginning"
    let .inl true := run (h true) | throwError "Missed the next mark"
  logInfo "Ran the row search with an early mark and both possible first observations."

/- Check that both directions actually use the program semantics.
The classification requires finite cover and the obstruction for
arbitrary adaptive comparisons, including any additional questions. -/
open ReasonProblem.Recognition in
set_option maxHeartbeats 12000000 in
run_cmd do
  let env ← getEnv
  let control := ((visitDependencies env ``Control.search).run {}).2
  for n in [``Control.table,``Control.calculate,``Control.forward,``Control.backward,
      ``Control.makes,``Description.questions,``Description.recover,``Description.written_back,
      ``Description.represents,``Description.shares_ok,``ReasonSpace.Paper.valid_iff_legal,
      ``ReasonProblem.Implementation.single,``ReasonProblem.Implementation.Device.exactly,
      ``Computable.find,``recognition,``Written.program,``correct,``terminates] do
    unless control.contains n do throwError "Missing program realization step {n}"
  let common := ((visitDependencies env ``ReasonProblem.Recognition.decision).run {}).2
  for n in [``transcript,``specified,``real_step,``ReasonProblem.FiniteRecord.execution,
      ``proposals,``Written.merge_ok,``one_row,``correct,``terminates] do
    unless common.contains n do throwError "Missing step of the decision equivalence {n}"
  let domains := ((visitDependencies env ``by_stability).run {}).2
  for n in [``decision_boundary,``unbounded_gap,``diagonal,``books,``both_lengths,
      ``length_unique,``bounded_decides,``test_ok,``finite_or,``ReasonProblem.Possibility.runs_iff,
      ``ReasonProblem.Possibility.cover_iff] do
    unless domains.contains n do throwError "Incomplete classification of two-sided evidence {n}"
  let yes := ((visitDependencies env ``recognition_boundary).run {}).2
  for n in [``infinite_gap,``splittable,``diagonal,``finite_decides,``finite_evidence] do
    unless yes.contains n do throwError "Incomplete classification of positive evidence {n}"
  let first := ((visitDependencies env ``count_decided).run {}).2
  for n in [``count_recognized,``simulate,``readings,``ReasonProblem.FirstSuccess.exact_index,
      ``certify,``right_count,``trials_ok] do
    unless first.contains n do throwError "Missing step on first-success inputs {n}"

open ReasonProblem.Recognition.Description in
run_cmd do
  let pair : Steps 3 := [some 1,some 0,none]
  let quarter := pair ++ [some 0,none]
  let same := pair ++ pair ++ [none]
  for (w,x,y) in [(pair,1,2), (quarter,1,4), (same,1,2), ([some 2],0,1)] do
    let data := shares 0 w
    let (num,den) := data 1
    unless num * y == x * (den+1) do throwError "Incorrect finite contribution"
    let mass := (List.finRange 3).foldl (fun t i => t + (data i).1) 0
    unless mass == den+1 do throwError "Lost mass computing finite contributions"
  logInfo "Checked finite descriptions of a label, a half, a quarter and a repeated participant."

open ReasonProblem.Diagrams.Reflection ReasonProblem.Diagrams
  ReasonProblem.Diagrams.Reflection.SetProof
  ReasonProblem.Diagrams.Reflection.SetProof.Check
  ReasonProblem.Diagrams.Reflection.FiniteProof
  ReasonProblem.Diagrams.Reflection.Sign in
run_cmd do
  let p := closed firstTwo
  for t in [byInfinity,byPair,byEmptyPower] do
    unless check classical p t do throwError "Rejected a proof of the first singleton"
  let damaged := issue (basicLeaf Ink.literal) fromInfinity
  if check classical p damaged || check classical p tip ||
      check classical (closed .bot) byInfinity then
    throwError "Accepted a bad premise, missing proof or altered conclusion"
  let sepCode := fork Ink.literal
    (fork tip (text (.more .nil) (SetLanguage.nonempty none)))
  let repCode := fork Ink.pair
    (fork Ink.literal (fork tip (text (.more (.more (.more .nil))) (.equal none (some (some none))))))
  let runCase := fun r q t => check r (closed q) (fork (fork tip t) repeatGiven)
  unless runCase axioms SetLanguage.nonemptyPart sepCode &&
      runCase axioms SetLanguage.constantImage repCode &&
      runCase axioms SetLanguage.choice (fork tip Ink.each) do
    throwError "Rejected a scheme instance or the Choice premise"
  let q := SetLanguage.emptySet
  let e := Formula.or q (SetLanguage.deny q)
  let caseCode := fork Ink.literal (fork tip (closed q))
  unless runCase classical e caseCode && !(runCase axioms e caseCode) do
    throwError "Failed to isolate a classical case split"
  let free := text (.more .nil) (.equal none none)
  let lacksSlot := fork Ink.pair (fork tip (text (.more (.more (.more .nil)))
    (.equal none (some (some none)))))
  if (parse .nil free).isSome || (axioms lacksSlot).isSome || check classical free byInfinity then
    throwError "Accepted a free variable without a binder"
  Lean.logInfo "Checked the first singleton, both schemes, Choice, classical logic and six invalid inputs."

open ReasonProblem.Diagrams.Reflection ReasonProblem.Diagrams
  ReasonProblem.Diagrams.Reflection.SetProof
  ReasonProblem.Diagrams.Reflection.SetProof.Check
  ReasonProblem.Diagrams.Reflection.SetProof.Completion
  ReasonProblem.Diagrams.Reflection.SetProof.Splits
  ReasonProblem.Diagrams.Reflection.FiniteProof
  ReasonProblem.Diagrams.Reflection.Sign in
run_cmd do
  let p := SetLanguage.infinity
  let q := closed (splitOn p)
  unless check axioms q (caseProof p) do
    throwError "Rejected the deduction of a case split from five explicit citations"
  let altered := fork (fork (cite Ink.literal) (cite Ink.pair))
    (fork (cite Ink.name) (fork (cite Ink.arrow) (citeSeparation p)))
  if check axioms q (issue altered (direct p)) then
    throwError "Accepted a proof with Choice changed to Foundation"
  Lean.logInfo "Checked a case split on Infinity and detected a change to the Choice citation."

open ReasonProblem.Diagrams.Reflection ReasonProblem.Diagrams
  ReasonProblem.Diagrams.Reflection.SetProof
  ReasonProblem.Diagrams.Reflection.SetProof.Check
  ReasonProblem.Diagrams.Reflection.SetProof.PartialImages
  ReasonProblem.Diagrams.Reflection.FiniteProof
  ReasonProblem.Diagrams.Reflection.Sign in
run_cmd do
  let s := Henkin.Block.more (.more .nil)
  let q : Matrix (Option (Option Empty)) :=
    .and (.member none (some none)) (.equal (some (some none)) (some (some (some none))))
  let p : Matrix (Option (Option (Option Empty))) :=
    .and (.member (some none) (some (some none)))
      (.or (.equal none (some (some (some none)))) (.member none (some (some (some (some none))))))
  let bindTwo := fun i => fork Ink.literal (fork Ink.literal (fork tip i))
  let sepCode := fork tip (fork Ink.literal (bindTwo (text (.more (.more s)) q)))
  let repCode := fork tip (fork Ink.pair (bindTwo (text (.more (.more (.more s))) p)))
  let neverDefined := fork tip (fork Ink.pair (fork tip tip))
  let t := fork (fork (fork tip (fork tip Ink.name)) (fork sepCode (fork repCode neverDefined)))
    repeatGiven
  let goal := closed (.and SetLanguage.extensionality
    (.and (.all (.all (testWithInput q))) (.and (.all (.all (withInput p))) (withInput .bot))))
  let u := fromExplicit.translate t
  let v := toOne.translate u
  unless check bothExplicit goal t && check axioms goal u && check oneScheme goal v &&
      check axioms goal (fromOne.translate v) && check bothExplicit goal (allowTests.translate v) do
    throwError "Failed to translate two parameterized schemes and a rule with no outputs"
  let bad := fork (fork tip (fork Ink.pair (fork tip (text (.more (.more (.more s))) p))))
    repeatGiven
  if check oneScheme goal t || check axioms goal (fromExplicit.translate bad) ||
      check oneScheme (closed .bot) v || check oneScheme goal (toOne.translate tip) then
    throwError "Accepted a forbidden tag, free variable, false goal or missing writing"
  Lean.logInfo "Translated a proof through all three scheme formats and detected four invalid inputs."

open ReasonProblem.Diagrams.Reflection
  ReasonProblem.Diagrams.Reflection.Sign
  ReasonProblem.Diagrams.Reflection.Target.Evidence.Machine
  ReasonProblem.Diagrams.Reflection.Target.Evidence.Machine.Tape in
run_cmd do
  let last := fork bracketBit tip
  let plan := Table.row tip bracketBit (.write blankBit .right blankBit)
    (.row blankBit blankBit (.write tip .left bracketBit)
      (.row bracketBit blankBit (.write bracketBit .stay last)
        (.row last bracketBit .yes (.default .no))))
  let m : Device := ⟨tip,plan⟩
  let run := fun (input : Sign) => do
    let mut c := m.program.initial.eval silent input
    for _ in [(),(),(),(),(),(),(),()] do
      match step m c with
      | .fork .tip d => c := d
      | _ => throwError "Unexpected stop in tape simulation"
    pure (step m c)
  unless equalParts (fork (← run (fork tip tip)) tip) do
    throwError "Failed right, left and stationary tape moves"
  unless equalParts (fork (step m (state ⟨tip,tip,tip⟩)) failed) do
    throwError "Missed a rejecting tape transition"
  Lean.logInfo "Tested the tape compiler with prefix input and moves in both directions."

open ReasonProblem.Diagrams.Reflection ReasonProblem.Diagrams
  ReasonProblem.Diagrams.Reflection.SetProof
  ReasonProblem.Diagrams.Reflection.SetProof.Check
  ReasonProblem.Diagrams.Reflection.SetProof.Completion.Revision
  ReasonProblem.Diagrams.Reflection.Interval.Possibility
  ReasonProblem.Diagrams.Reflection.Sign in
run_cmd do
  let e := proofAddress firstTwo
  let file := fork byInfinity tip
  if guess tip e || guess (fork tip tip) e || guess file (proofAddress .bot) then
    throwError "Accepted a proof absent from the trial file"
  unless guess file e && guess (fork tip file) e do
    throwError "Missed or lost a proof in the trial file"
  unless guess tip selfAddress && guess tip tip do
    throwError "Unexpected initial guess before either rejection has been seen"
  let f := fun _ => bit firstTwo
  let reply := protect f (fun b => fork byInfinity b) (fork tip tip) tip
  unless (f tip).run reply && (f tip).run (fork byInfinity reply) do
    throwError "The challenge response missed the new proof"
  Lean.logInfo "Checked the provisional answers, newly found proof and response to a further search."
