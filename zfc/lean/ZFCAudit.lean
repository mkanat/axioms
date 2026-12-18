import ReasonZFC
import ProblemAudit.Core

open Lean ProblemAudit

private def zfcRules : Rules where
  library := `ReasonZFC
  strictNamespaces := [`ReasonProblem.Diagrams]
  notationNamespaces := [`MembershipSyntax]

set_option maxHeartbeats 8000000 in
run_cmd auditLibrary zfcRules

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
    unless zfcRules.library.isPrefixOf m do continue
    let some i := env.getModuleIdx? m | throwError "Missing module {m}"
    for info in env.header.moduleData[i]!.constants do
      unless zfcRules.isNotation info do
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
