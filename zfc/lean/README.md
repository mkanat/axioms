# Lean checks for the ZFC papers

[Papers](../README.md) · [Project](ReasonZFC.lean) · [Audit](ZFCAudit.lean)

This project depends on the [mathematics project](../../math/lean/README.md).
Import the modules under `ReasonZFC.Diagrams`. The declarations keep their
original `ReasonProblem.Diagrams` namespace. The two projects share the
[dependency checks](../../math/lean/ProblemAudit/Core.lean).

## Running the checks

Run the following commands from this directory using the pinned Lean toolchain.

```sh
lake exe cache get
lake build
lake test
```

The audit checks that every source file in `ReasonZFC/` is imported. It rejects
dependencies on Lean axioms in the strict core, including classical choice. A
theorem may still have explicit hypotheses. The papers explain which conclusions
depend on those assumptions.

To replay the proofs in the kernel one module at a time, run

```sh
find ReasonZFC -name '*.lean' -print | while read -r file; do
  module=$(printf '%s' "${file%.lean}" | tr / .)
  lake env leanchecker -v "$module" || exit 1
done
```

## Sets from Possible Answers

[Paper](../unworkable/sets_from_possible_answers.md)

The `Diagrams` namespace is in the strict core. A label is a Collection numeral.
A name consists of an arrow predicate on labels, its induction test and a root.
Equality of values is expressed by a relation throughout.

[ZFCAudit](ZFCAudit.lean) separately follows the dependencies of every
non-notation declaration in these files. Its additional check permits the
Collection syntax, the numeral, finite arithmetic and its written proof
language, the comparison and coding of numerals, and the named spelling and
legality checks used for Collection levels. Outside these it allows only Lean's
initial language and the two-argument equality rule `congrArg₂`. The strict
check rejects even a transitive use of a Lean axiom. In particular no theorem
about Euclidean representation or about a completed real line enters these
proofs.

- [Equality](ReasonZFC/Diagrams/Equality.lean) proves `extensionality` and
  `induction`. [Assembly](ReasonZFC/Diagrams/Assembly.lean) proves `assembled`,
  `empty_set`, `pairing`, `in_union` and `separation`.
- [Infinity](ReasonZFC/Diagrams/Infinity.lean) proves `old_membership`,
  `infinity`, `least_inductive` and `every_subset`.
  [Subsets](ReasonZFC/Diagrams/Subsets.lean) proves `escape` and `no_power`
  without excluded middle. [Minima](ReasonZFC/Diagrams/Minima.lean) proves
  `power_iff` with classical case distinction explicit.
- [Functions](ReasonZFC/Diagrams/Functions.lean) verifies Kuratowski pairs and
  graphs. [Choice](ReasonZFC/Diagrams/Choice.lean) proves `foundation`,
  `select`, `choice` and `countable`. The latter supplies an internal graph
  injecting each set into the natural numbers.
- [Replacement](ReasonZFC/Diagrams/Replacement.lean) proves `from_bound`,
  `replacement_iff` and `all_iff`. The last theorem concerns arbitrary invariant
  relations in the proof. [Formulas](ReasonZFC/Diagrams/Formulas.lean) checks
  invariance for first-order formulas, `separation_scheme`, `replacement_scheme`
  and `Reader.truth`. [Reader](ReasonZFC/Diagrams/Reader.lean) checks the
  interpretation by a reader representing all predicates. See `check`,
  `link_iff`, `member_iff` and `covers`.
- [Systems](ReasonZFC/Diagrams/Systems.lean) proves `represented`,
  `set_language`, `sentence`, `every_predicate` and `missing_subset` for any
  reader with the stated representation property. The reader takes a proposition
  at each position. It uses no selection of Boolean values. All the diagram
  modules are strictly audited. The proof of the reader property in the appendix
  and the proof of simultaneous selection in
  [Can We Choose All the Presentations?](../support/choosing_presentations.md)
  are written arguments.

## Does the Flexibility of Collections Give Us Power Sets?

[Paper](../unworkable/power_sets_from_possible_answers.md)

The namespace `ReasonProblem.Diagrams.Extended` uses the same strict dependency
check as the diagrams. `Cases` abbreviates the hypothesis that for every
proposition either it or its negation holds. No axiom supplies this hypothesis.
It is explicit at the uses of classical reasoning. The reader encoding in §2.2
is a written proof. The following checks start with the old diagram predicates.

- [Sequence](ReasonZFC/Diagrams/Sequence.lean) checks finite lists and
  `finite_witnesses`. [Descriptions](ReasonZFC/Diagrams/Descriptions.lean)
  defines the grammar with indices for the two restrictions on entries and
  arguments. [Inclusion](ReasonZFC/Diagrams/Inclusion.lean) defines `Sub`, `Eqv`
  and `Inside`. See `Sub.trans`, `Sub.push` and `inside_congr`.
  [Height](ReasonZFC/Diagrams/Height.lean) proves `finite_test`, replacing the
  definition by closure under the comparison rules with a fixed number of
  applications of `Local` for the particular inputs.
- [Rules](ReasonZFC/Diagrams/Rules.lean) proves the membership clauses.
  [Fresh](ReasonZFC/Diagrams/Fresh.lean) checks `abundant` and `small_list`.
  [Marked](ReasonZFC/Diagrams/Marked.lean) proves `marked_escape`.
  [Avoidance](ReasonZFC/Diagrams/Avoidance.lean) proves `avoid`. In the final
  case it removes one varying member to distinguish proposed subsets.
  [Powers](ReasonZFC/Diagrams/Powers.lean) proves `complete`, `ext` and
  `power_set` with `Cases`. The quantifier over subsets has no height bound.
- [MoreSets](ReasonZFC/Diagrams/MoreSets.lean) proves `pairing`, `unite`,
  `infinity`, `induction` and `foundation`. The last takes `Cases`.
  [OrderedPairs](ReasonZFC/Diagrams/OrderedPairs.lean) verifies both slots of
  each ordered pair. [ChoiceGraph](ReasonZFC/Diagrams/ChoiceGraph.lean) proves
  `choice` with `Cases`, combining the old graph and finitely many further
  pairs. The conclusion requires a graph in the interpretation.
- [Failures](ReasonZFC/Diagrams/Failures.lean) proves `separate_old`,
  `no_separation`, `singleton_function` and `no_singletons`.
  [Layers](ReasonZFC/Diagrams/Layers.lean) proves `descends` and `no_layers`.
  [Iteration](ReasonZFC/Diagrams/Iteration.lean) proves `iterate_ordinal` and
  `no_bound_on_iterates`.
  [IterationFormula](ReasonZFC/Diagrams/IterationFormula.lean) verifies the
  translation into first-order syntax and proves `Internal.no_bounds_scheme`
  with `Cases`.
- [Unconditional](ReasonZFC/Diagrams/Unconditional.lean) checks `omega_exact`,
  `power_exact`, `successive_powers`, `all_iterates` and `no_container` with
  **no case hypothesis**. The first level is the old natural numbers. Each next
  level is an actual power set of its predecessor in the enlarged
  interpretation.
- [CollectionLevels](ReasonZFC/Diagrams/CollectionLevels.lean) proves
  `collection_step` for a writing on any two distinct individuals. See also
  `numbers`, `spelling_iff`, `same_level` and `misses_level`. A `Count` is a
  written term on two roles satisfying the numeral grammar. The separate
  comparison with Lean's natural numbers in `Current` plays no part in this
  proof.

## Can We Keep Power Set and Separation Together?

[Paper](../support/combining_power_set_and_separation.md)

The namespace `ReasonProblem.Diagrams.Coding` is strictly audited. None of these
proofs takes a choice or excluded-middle hypothesis.

- [Diagonal](ReasonZFC/Diagrams/Diagonal.lean) proves `omission` and
  `obstruction` using the actual syntax of a single Separation instance.
  [Translation](ReasonZFC/Diagrams/Translation.lean) defines the source
  language, its interpretation and its translation.
  [Faithful](ReasonZFC/Diagrams/Faithful.lean) proves `Frame.truth` by matching
  arguments one at a time.
- [CodingTests](ReasonZFC/Diagrams/CodingTests.lean) builds the two formulas.
  [NoFaithful](ReasonZFC/Diagrams/NoFaithful.lean) proves
  `Presentation.detects`, `reads` and `omitted` assuming the numeral test is
  expressible. [Codes](ReasonZFC/Diagrams/Codes.lean) begins its derivation from
  just validity and incidence. [CodeRows](ReasonZFC/Diagrams/CodeRows.lean)
  proves `Codes.runs`, `last`, `trace_iff`, `restrict_rows` and `finite_rows`.
  The table can be blank after the requested numeral. No source of earlier
  decisions is used.
- [SourceTests](ReasonZFC/Diagrams/SourceTests.lean) and
  [NumeralSyntax](ReasonZFC/Diagrams/NumeralSyntax.lean) construct the numeral
  test. [NoCoding](ReasonZFC/Diagrams/NoCoding.lean) verifies `Codes.query_iff`,
  `no_separation` and `missing`.
  [BoundedTests](ReasonZFC/Diagrams/BoundedTests.lean) checks all the quantifier
  bounds in `no_limited_separation`.
- [OldPart](ReasonZFC/Diagrams/OldPart.lean) transfers bounded formulas and
  verifies the numeral and subset requirements for an extension of diagrams.
  [TripleTests](ReasonZFC/Diagrams/TripleTests.lean) and
  [Tables](ReasonZFC/Diagrams/Tables.lean) supply bounded numerical tests by
  means of old triples. [Extension](ReasonZFC/Diagrams/Extension.lean) gives
  `Scheme.obstruction` and `Scheme.no_extension`. The input `Scheme` describes
  the proposed coding with a fixed formula for its domain and one for
  membership. `Context.pack` proves the finite parameter step.
- [AddTests](ReasonZFC/Diagrams/AddTests.lean) constructs the numeral tests even
  for an initial vocabulary without them. See `unchanged`,
  `Scheme.incompatibility` and `Scheme.no_joint_interpretation`.

## Can Reasoning About All Answers Prove ZFC?

[Paper](../unworkable/limits_of_proofs_about_possible_answers.md)

In `ReasonProblem.Diagrams.Reflection` the proof system is deeply embedded. The
only constructors of `Use` start with the fixed list of rules, project a part,
supply an actual sign or apply a rule to a matching prior mark. There is no
constructor for a Lean proof of the meaning of a claim. The calculus includes
comprehension as a deliberate upper bound.

- [Forks](ReasonZFC/Diagrams/Forks.lean) gives `Sign.present` and
  `Sign.exact_label`. [ClosedRules](ReasonZFC/Diagrams/ClosedRules.lean) and
  [RuleLanguage](ReasonZFC/Diagrams/RuleLanguage.lean) check rule transfer and
  `Rules.says`. [SelfQuestion](ReasonZFC/Diagrams/SelfQuestion.lean) builds the
  actual formula and proves `fixed`.
  [Inspection](ReasonZFC/Diagrams/Inspection.lean) proves `actual`,
  `Copy.reflect` and `unmarked`.
- [SymbolRules](ReasonZFC/Diagrams/SymbolRules.lean) and
  [SlotRules](ReasonZFC/Diagrams/SlotRules.lean) write the constructors and slot
  patterns. [RewriteBook](ReasonZFC/Diagrams/RewriteBook.lean) and
  [ProofBook](ReasonZFC/Diagrams/ProofBook.lean) give the whole list of rules,
  `Raw.calculus`.
- [StableTest](ReasonZFC/Diagrams/StableTest.lean),
  [ReadSigns](ReasonZFC/Diagrams/ReadSigns.lean) and
  [CheckMarks](ReasonZFC/Diagrams/CheckMarks.lean) give a constructive reading
  of raw marks. [CheckLetters](ReasonZFC/Diagrams/CheckLetters.lean) and
  [CheckRewrite](ReasonZFC/Diagrams/CheckRewrite.lean) check substitution.
  [CheckInference](ReasonZFC/Diagrams/CheckInference.lean) and
  [CheckPrinciples](ReasonZFC/Diagrams/CheckPrinciples.lean) finish soundness
  and prove `Raw.consistent`.
- [ProofReading](ReasonZFC/Diagrams/ProofReading.lean) and
  [MissingProof](ReasonZFC/Diagrams/MissingProof.lean) prove `Raw.inspection`,
  `gap`, `no_proof`, `unavailable` and `no_denial`. These last two rule out
  proofs of specific formulas in the object calculus.
- [LocalTables](ReasonZFC/Diagrams/LocalTables.lean),
  [CombineTables](ReasonZFC/Diagrams/CombineTables.lean) and
  [Trace](ReasonZFC/Diagrams/Trace.lean) prove `Generation.total`, `uniqueAt`,
  `carry` and `one_trace`. These are semantic transfer lemmas. The arithmetic
  construction of truth tables and the proof transformation of Theorem 1 are
  written arguments. The
  [later Lean proof](#a-finite-obstruction-to-interpreting-zfc) checks the full
  conclusion by a different argument.

## Writing the Space Axioms as Formulas

[Paper](../unworkable/writing_the_space_axioms.md)

The grammar of the space paper, formulas about it and the proof checker have
separate jobs. All are in `ReasonProblem.Diagrams.Reflection`.

- [ParticipantGrammar](ReasonZFC/Diagrams/ParticipantGrammar.lean) gives the
  actual finite rules. [GrammarReading](ReasonZFC/Diagrams/GrammarReading.lean)
  proves the five equivalences with finite derivability.
  [LegalStock](ReasonZFC/Diagrams/LegalStock.lean) and
  [CurrentStock](ReasonZFC/Diagrams/CurrentStock.lean) check the individual
  labels, support and fresh names.
- [SpaceLanguage](ReasonZFC/Diagrams/SpaceLanguage.lean) and
  [SpaceAxioms](ReasonZFC/Diagrams/SpaceAxioms.lean) write the tests and all the
  comparison laws. [GrammarTest](ReasonZFC/Diagrams/GrammarTest.lean),
  [ParticipantTest](ReasonZFC/Diagrams/ParticipantTest.lean),
  [DomainReading](ReasonZFC/Diagrams/DomainReading.lean) and
  [LawReading](ReasonZFC/Diagrams/LawReading.lean) compare the formulas with
  their meanings. See `grammarTest`, `askAt`, `lawsAt` and `completionAt`. The
  interpretation of the classical abbreviations for existence and disjunction
  uses an explicit case parameter.
- [CompareBothWays](ReasonZFC/Diagrams/CompareBothWays.lean) checks Agreement,
  Balance and Affinity with both orientations. The formula `balance` combines
  Balance and Affinity under the same two quantifiers.
  [RecordFormula](ReasonZFC/Diagrams/RecordFormula.lean) proves `consistentAt`,
  `forcesAt` and `existingDecision`.
  [RegroupCheck](ReasonZFC/Diagrams/RegroupCheck.lean) verifies `paper_identity`
  and `paper_legal` against the space paper's inductive rules, with no
  conversion via numerical weights.
- [Deductions](ReasonZFC/Diagrams/Deductions.lean) defines `Raw.bare` and
  `Certificate`. [Assume](ReasonZFC/Diagrams/Assume.lean),
  [SlotProofs](ReasonZFC/Diagrams/SlotProofs.lean),
  [FormulaProofs](ReasonZFC/Diagrams/FormulaProofs.lean) and
  [UseRule](ReasonZFC/Diagrams/UseRule.lean) construct proofs in that calculus.
  [RepeatedReference](ReasonZFC/Diagrams/RepeatedReference.lean) supplies
  `no_repeat_proof : Certificate forbidRepeat`, with no case parameter,
  comprehension or induction rule in the smaller book.

## A Finite Proof of Infinity

[Paper](../unworkable/a_finite_proof_of_infinity.md)

All modules below are in `ReasonProblem.Diagrams.Reflection`.

- [InfiniteQuestions](ReasonZFC/Diagrams/InfiniteQuestions.lean),
  [QuestionBound](ReasonZFC/Diagrams/QuestionBound.lean) and
  [QuestionReplies](ReasonZFC/Diagrams/QuestionReplies.lean) prove
  `Space.threshold`, `Space.anyRecord`, `Space.fixedAnswers` and
  `Space.notAllPatterns` about the stock grammar and lawful replies.
- In `FiniteProof`, [LastRule](ReasonZFC/Diagrams/LastRule.lean),
  [ProofSyntax](ReasonZFC/Diagrams/ProofSyntax.lean) and
  [ProofMeaning](ReasonZFC/Diagrams/ProofMeaning.lean) define the grammar test,
  first-order formulas and their meaning.
  [ObjectProof](ReasonZFC/Diagrams/ObjectProof.lean) gives the complete list of
  proof constructors. [ObjectSound](ReasonZFC/Diagrams/ObjectSound.lean) proves
  soundness for arbitrary grammars.
- [Predecessors](ReasonZFC/Diagrams/Predecessors.lean),
  [OrdinalNames](ReasonZFC/Diagrams/OrdinalNames.lean),
  [SetSentences](ReasonZFC/Diagrams/SetSentences.lean) and
  [Schemes](ReasonZFC/Diagrams/Schemes.lean) give the two rules, interpretation,
  target sentences and schemes with parameters.
- [DeepInfinity](ReasonZFC/Diagrams/DeepInfinity.lean),
  [DeepFoundation](ReasonZFC/Diagrams/DeepFoundation.lean),
  [DeepChoice](ReasonZFC/Diagrams/DeepChoice.lean),
  [NoSingleton](ReasonZFC/Diagrams/NoSingleton.lean) and
  [ConstantImage](ReasonZFC/Diagrams/ConstantImage.lean) supply proofs with the
  structural induction rule disabled. Choice holds here because every family of
  nonempty sets is empty.
- [PredecessorInduction](ReasonZFC/Diagrams/PredecessorInduction.lean),
  [NumberCases](ReasonZFC/Diagrams/NumberCases.lean),
  [DeepNoPower](ReasonZFC/Diagrams/DeepNoPower.lean),
  [SameMembers](ReasonZFC/Diagrams/SameMembers.lean),
  [DeepExtensionality](ReasonZFC/Diagrams/DeepExtensionality.lean),
  [UnionReading](ReasonZFC/Diagrams/UnionReading.lean) and
  [DeepUnion](ReasonZFC/Diagrams/DeepUnion.lean) finish the table with induction
  enabled.
- [OrderReading](ReasonZFC/Diagrams/OrderReading.lean) proves `members`,
  `betweenNumbers`, `correspondence` and `correspondenceExact`.
  [OrdinalInterpretation](ReasonZFC/Diagrams/OrdinalInterpretation.lean) checks
  the translation for every set formula. See `fragment` for six certificates and
  `limits` for four exclusions in this one interpretation.

## A Model for the Proof Rules

[Paper](../unworkable/a_model_for_the_proof_rules.md)

All declarations are in `ReasonProblem.Diagrams.Reflection.Henkin`. Classical
cases are an explicit hypothesis of the model construction. The following
argument never uses Lean's axiom of choice.

- [ClassicalSteps](ReasonZFC/Diagrams/ClassicalSteps.lean),
  [InstanceFormula](ReasonZFC/Diagrams/InstanceFormula.lean),
  [FreshLetters](ReasonZFC/Diagrams/FreshLetters.lean),
  [FormulaNumbers](ReasonZFC/Diagrams/FormulaNumbers.lean),
  [LayoutProof](ReasonZFC/Diagrams/LayoutProof.lean),
  [WitnessSlot](ReasonZFC/Diagrams/WitnessSlot.lean) construct proofs on every
  layout and introduce a fresh letter. See `possibleStart`, `generalizeN` and
  `generalizeP`.
- [DecideLine](ReasonZFC/Diagrams/DecideLine.lean),
  [DecisionsTogether](ReasonZFC/Diagrams/DecisionsTogether.lean),
  [TruthClauses](ReasonZFC/Diagrams/TruthClauses.lean),
  [TermModel](ReasonZFC/Diagrams/TermModel.lean),
  [TermEquality](ReasonZFC/Diagrams/TermEquality.lean),
  [TheoryPrinciples](ReasonZFC/Diagrams/TheoryPrinciples.lean),
  [FalseAnswer](ReasonZFC/Diagrams/FalseAnswer.lean) give the decisions,
  witnesses, truth lemma, equality and two principles. See `truth`, `sound`,
  `comprehension` and `modelMark`.
- [Scopes](ReasonZFC/Diagrams/Scopes.lean),
  [DefinableRows](ReasonZFC/Diagrams/DefinableRows.lean),
  [LetterTests](ReasonZFC/Diagrams/LetterTests.lean),
  [InternalAlphabet](ReasonZFC/Diagrams/InternalAlphabet.lean) require actual
  formulas for comprehension and for the five tests on names.
- [LocalReadings](ReasonZFC/Diagrams/LocalReadings.lean),
  [VisibleTables](ReasonZFC/Diagrams/VisibleTables.lean),
  [TableComparison](ReasonZFC/Diagrams/TableComparison.lean),
  [WriteTables](ReasonZFC/Diagrams/WriteTables.lean),
  [JoinReadings](ReasonZFC/Diagrams/JoinReadings.lean),
  [EveryInput](ReasonZFC/Diagrams/EveryInput.lean),
  [Pullback](ReasonZFC/Diagrams/Pullback.lean) verify the local tables,
  induction on definable conditions and `Atlas.obstruction`.
- [NoCertificate](ReasonZFC/Diagrams/NoCertificate.lean) gives the unprovability
  test `noCertificate` for actual proof-book derivations and an explicit
  `notDefinable` example. The construction of an inspection from the proposed
  set axioms is a separate step.

## Recursion in a Proposed Interpretation

[Paper](../unworkable/recursion_in_a_proposed_interpretation.md)

These are **conditional** results about the set axioms under test. No set theory
is assumed in the proof about the space axioms.

- [RepresentedObjects](ReasonZFC/Diagrams/RepresentedObjects.lean),
  [SetContext](ReasonZFC/Diagrams/SetContext.lean),
  [SetDefinitions](ReasonZFC/Diagrams/SetDefinitions.lean),
  [Fragment](ReasonZFC/Diagrams/Fragment.lean),
  [BasicSetTerms](ReasonZFC/Diagrams/BasicSetTerms.lean) implement values with
  existing names, formulas for definitions and the hypotheses on a proposed
  interpretation. `Fragment.separate` takes the syntax of a set formula and an
  assignment.
- [SuccessorCarrier](ReasonZFC/Diagrams/SuccessorCarrier.lean),
  [BranchTags](ReasonZFC/Diagrams/BranchTags.lean),
  [BranchRecovery](ReasonZFC/Diagrams/BranchRecovery.lean),
  [InternalSigns](ReasonZFC/Diagrams/InternalSigns.lean) prove Theorem 1
  including the recovery of both entries and induction limited to definable
  conditions.
- [OrderedTerms](ReasonZFC/Diagrams/OrderedTerms.lean),
  [SetGraphs](ReasonZFC/Diagrams/SetGraphs.lean) construct ordered pairs,
  products and definable tables within the interpretation.
- [LocalRows](ReasonZFC/Diagrams/LocalRows.lean),
  [CompatibleRows](ReasonZFC/Diagrams/CompatibleRows.lean),
  [CombinedRows](ReasonZFC/Diagrams/CombinedRows.lean),
  [RowRecursion](ReasonZFC/Diagrams/RowRecursion.lean) prove Theorem 2.
  `Operation.equation` gives the equations of the whole table and
  `Operation.unique` gives uniqueness up to the proposed equality.

## Inspecting the Proof Rules from Within

[Paper](../unworkable/inspecting_the_proof_rules_from_within.md)

Theorem 2 is conditional on the set axioms under test. Theorem 1 is a
contradiction in the term model of the specified proof calculus, with classical
cases displayed as a metatheoretic hypothesis.

- [InternalFunctions](ReasonZFC/Diagrams/InternalFunctions.lean),
  [BindingSlots](ReasonZFC/Diagrams/BindingSlots.lean),
  [PairedColumns](ReasonZFC/Diagrams/PairedColumns.lean),
  [BoundAlphabet](ReasonZFC/Diagrams/BoundAlphabet.lean),
  [CodeBranches](ReasonZFC/Diagrams/CodeBranches.lean) give function spaces,
  slot changes and interpretation of the constructors.
- [EvaluatingTerms](ReasonZFC/Diagrams/EvaluatingTerms.lean),
  [TermEquations](ReasonZFC/Diagrams/TermEquations.lean),
  [TermOutputs](ReasonZFC/Diagrams/TermOutputs.lean),
  [TruthTable](ReasonZFC/Diagrams/TruthTable.lean),
  [TruthEquations](ReasonZFC/Diagrams/TruthEquations.lean),
  [MovingSlots](ReasonZFC/Diagrams/MovingSlots.lean),
  [MoveEquations](ReasonZFC/Diagrams/MoveEquations.lean) construct the four
  evaluation and substitution tables.
- [MarkTests](ReasonZFC/Diagrams/MarkTests.lean),
  [ReadingMarks](ReasonZFC/Diagrams/ReadingMarks.lean),
  [MarkEquations](ReasonZFC/Diagrams/MarkEquations.lean),
  [ReadingRules](ReasonZFC/Diagrams/ReadingRules.lean) define one set of marks
  by Separation.
- [InternalLookups](ReasonZFC/Diagrams/InternalLookups.lean),
  [InternalRewriting](ReasonZFC/Diagrams/InternalRewriting.lean),
  [InspectionLogic](ReasonZFC/Diagrams/InspectionLogic.lean),
  [InspectionBinders](ReasonZFC/Diagrams/InspectionBinders.lean),
  [InspectionEquality](ReasonZFC/Diagrams/InspectionEquality.lean),
  [InspectionInduction](ReasonZFC/Diagrams/InspectionInduction.lean),
  [InspectionClosure](ReasonZFC/Diagrams/InspectionClosure.lean) check every
  inference. See `instanceRow` for the subset used at comprehension and
  `inspectionClosed` for Lemma 3.
- [ReadingExpressions](ReasonZFC/Diagrams/ReadingExpressions.lean),
  [ReadingQuestion](ReasonZFC/Diagrams/ReadingQuestion.lean),
  [InternalOmission](ReasonZFC/Diagrams/InternalOmission.lean) evaluate the
  single question and prove Theorem 2 as `internalOmission`.
- [SetPresentation](ReasonZFC/Diagrams/SetPresentation.lean),
  [PresentingFormulas](ReasonZFC/Diagrams/PresentingFormulas.lean),
  [SignsByLetter](ReasonZFC/Diagrams/SignsByLetter.lean),
  [PartialNames](ReasonZFC/Diagrams/PartialNames.lean) give the formulas for the
  five tests on names, including a restricted domain.
- [SetCandidates](ReasonZFC/Diagrams/SetCandidates.lean),
  [FreePositions](ReasonZFC/Diagrams/FreePositions.lean),
  [ChangingParameters](ReasonZFC/Diagrams/ChangingParameters.lean),
  [TestedAxioms](ReasonZFC/Diagrams/TestedAxioms.lean),
  [CandidateNames](ReasonZFC/Diagrams/CandidateNames.lean) transfer the pure
  sentences, limit each scheme instance to a finite stack of parameters and
  prove Theorem 1 as `Candidate.Names.excluded`.

## Translating the Set Axioms

[Paper](../unworkable/translating_set_axioms.md)

- [VariableChanges](ReasonZFC/Diagrams/VariableChanges.lean),
  [BindingBlocks](ReasonZFC/Diagrams/BindingBlocks.lean),
  [TupleSlots](ReasonZFC/Diagrams/TupleSlots.lean) expand finite blocks of both
  kinds of quantifier.
- [InterpretationTests](ReasonZFC/Diagrams/InterpretationTests.lean),
  [TranslatingSets](ReasonZFC/Diagrams/TranslatingSets.lean) give the three
  formulas of an interpretation, the recursive translation and Lemma 2,
  `Interpretation.translated`.
- [TupleContexts](ReasonZFC/Diagrams/TupleContexts.lean),
  [TupleWitnesses](ReasonZFC/Diagrams/TupleWitnesses.lean) quantify over tuples
  in arbitrary larger scopes.
- [TaggingTuples](ReasonZFC/Diagrams/TaggingTuples.lean),
  [OneTupleName](ReasonZFC/Diagrams/OneTupleName.lean),
  [TupleRecognition](ReasonZFC/Diagrams/TupleRecognition.lean),
  [TupleIncidence](ReasonZFC/Diagrams/TupleIncidence.lean) supply a predicate
  name for each tuple and formulas for the tests in §3. `Interpretation.names`
  supplies the required representation without making a simultaneous choice of
  names.
- [SubstitutionSentence](ReasonZFC/Diagrams/SubstitutionSentence.lean),
  [CommonParameters](ReasonZFC/Diagrams/CommonParameters.lean) state the
  requirements as finite proofs of explicit formulas. `Interpretation.noFixed`
  and `Interpretation.noCommon` prove Theorem 1 for the fragment. `noFixedZFC`
  and `noCommonZFC` specialize it to ZFC.

These are theorems about the proof rules with `Space.ClassicalCases` explicit.
They include arbitrary finite numbers of writing and predicate slots. The shared
parameter condition has a proof of existence.

## A Finite Obstruction to Interpreting ZFC

[Paper](../unworkable/a_finite_obstruction_to_interpreting_zfc.md)

The theorems are in `ReasonProblem.Diagrams.Reflection.Approximation`.

- [MembershipLetters](ReasonZFC/Diagrams/MembershipLetters.lean),
  [WitnessLetter](ReasonZFC/Diagrams/WitnessLetter.lean) give an address for
  each set formula with letters, and supply fresh letters without changing the
  earlier decisions.
- [FiniteLists](ReasonZFC/Diagrams/FiniteLists.lean),
  [ExtendingLists](ReasonZFC/Diagrams/ExtendingLists.lean),
  [FiniteDecisions](ReasonZFC/Diagrams/FiniteDecisions.lean),
  [LimitClauses](ReasonZFC/Diagrams/LimitClauses.lean),
  [LimitModel](ReasonZFC/Diagrams/LimitModel.lean) give the compactness
  argument. Lemma 3 is `compact`. It transfers every single truth in the limit
  back to some presentation with the given finite requirements.
- [BracketReadings](ReasonZFC/Diagrams/BracketReadings.lean),
  [VisibleReadings](ReasonZFC/Diagrams/VisibleReadings.lean) give the graph
  formula in the limit and show that a presentation in the term model cannot
  have a definable bracket with the required omission.
- [ReadingSlots](ReasonZFC/Diagrams/ReadingSlots.lean),
  [ReadingCondition](ReasonZFC/Diagrams/ReadingCondition.lean),
  [ReadingExpressionsAtSlots](ReasonZFC/Diagrams/ReadingExpressionsAtSlots.lean),
  [ReadingTheBook](ReasonZFC/Diagrams/ReadingTheBook.lean),
  [FiniteOmission](ReasonZFC/Diagrams/FiniteOmission.lean) build one membership
  formula for a reading of a book of rules. See `reportAt`, `noLimit` and
  `finite`.
- [FiniteInterpretations](ReasonZFC/Diagrams/FiniteInterpretations.lean),
  [SeparateProofs](ReasonZFC/Diagrams/SeparateProofs.lean) give Lemma 2 and
  Theorem 1. `finiteObstruction` and `finiteZFC` exclude joint proofs even if
  the interpretation can change with the finite conjunction. `oneList` handles
  all three proof formats with the same list.

These statements use the explicit metatheoretic hypothesis
`Space.ClassicalCases`. `Part` is a finite tree of conjunctions with axioms at
the leaves. The proof establishes existence of an obstructing tree without
extracting its individual leaves.

## The Observer and the Empty Set

[Paper](../unworkable/the_observer_and_the_empty_set.md)

- [OtherThanTheObserver](ReasonZFC/Diagrams/OtherThanTheObserver.lean),
  [AnonymousIndividuals](ReasonZFC/Diagrams/AnonymousIndividuals.lean),
  [DifferenceFormulas](ReasonZFC/Diagrams/DifferenceFormulas.lean),
  [MissingMembership](ReasonZFC/Diagrams/MissingMembership.lean) test membership
  defined by Difference with the Observer as a parameter. `firstStage` gives the
  positive example. `differentIsNotMembership` uses the transposition of two
  anonymous individuals. `insufficient` applies it to Extensionality, Pairing
  and Foundation.
- [MembershipByFormation](ReasonZFC/Diagrams/MembershipByFormation.lean) checks
  all four legal Collections in `legal`. The regrouping in `regroups` gives
  `mutualMembers`. The theorem `directImpossible` also allows different
  interpretations of equality.
- [MembershipDeductions](ReasonZFC/Diagrams/MembershipDeductions.lean),
  [TheFirstSingleton](ReasonZFC/Diagrams/TheFirstSingleton.lean) give rules with
  a premise, prove `Deduction.sound` and build the proof trees `allSingles`,
  `fromInfinity`, `fromPower` and `different`. They use the same syntax for the
  target as the translation theorems.
- [TheFirstPowerSet](ReasonZFC/Diagrams/TheFirstPowerSet.lean),
  [SuccessorOrder](ReasonZFC/Diagrams/SuccessorOrder.lean),
  [OrdinalSubsets](ReasonZFC/Diagrams/OrdinalSubsets.lean),
  [LocalPowerSets](ReasonZFC/Diagrams/LocalPowerSets.lean) return to the finite
  proofs with the two rules for predecessor marks. `powerAtZero` and
  `proves_singletonScope` use no induction rule. `raiseBoth` and `internalPower`
  give the step used in `proves_powerScope`. None of the proofs in this section
  needs a choice or classical cases hypothesis.

## Does Change Help Us Derive Set Theory?

[Paper](../unworkable/change_and_the_proof_rules.md)

- [ChangingAnswers](ReasonZFC/Diagrams/ChangingAnswers.lean),
  [TwoPositions](ReasonZFC/Diagrams/TwoPositions.lean) give the tests for
  keeping other relationships fixed and responding to a trigger.
  `preservedAfter` locates the system that must be extended. `schedules` and
  `missingSchedule` require two given positions.
- [WrittenChanges](ReasonZFC/Diagrams/WrittenChanges.lean),
  [RecordingChanges](ReasonZFC/Diagrams/RecordingChanges.lean),
  [ExtendingRecords](ReasonZFC/Diagrams/ExtendingRecords.lean),
  [AllResponses](ReasonZFC/Diagrams/AllResponses.lean) interpret rules in the
  model of the proof calculus. `Policy.covers` gives a record for any input.
  `Policy.history` gives a common table for a determinate rule.
  `Policy.Run.uniqueAt` checks agreement of all such tables on pairs.
- [EvolutionSentence](ReasonZFC/Diagrams/EvolutionSentence.lean),
  [ReadingTransitions](ReasonZFC/Diagrams/ReadingTransitions.lean),
  [ReadingRecords](ReasonZFC/Diagrams/ReadingRecords.lean) write the two
  permissions with the hypotheses and all parameters bound.
  `Specification.holds` verifies each sentence in the model.
- [ProofsWithChanges](ReasonZFC/Diagrams/ProofsWithChanges.lean) allows these
  sentences explicitly in `WithChanges`. The theorem `Change.limit` gives one
  finite obstruction even with this grant. `Change.noZFC` applies it to all of
  ZFC. The argument about proofs takes classical cases explicitly. No
  declaration assumes a physical move, invokes Choice or imports the time
  formalization.

## Comparing Two Patterns with Collections

[Paper](../unworkable/comparing_two_patterns.md)

[IntervalPatterns](ReasonZFC/Diagrams/IntervalPatterns.lean),
[IntervalQuestions](ReasonZFC/Diagrams/IntervalQuestions.lean) check formation
and Participation. [IntervalEvidence](ReasonZFC/Diagrams/IntervalEvidence.lean),
[IntervalOrder](ReasonZFC/Diagrams/IntervalOrder.lean),
[ComparingPatterns](ReasonZFC/Diagrams/ComparingPatterns.lean) construct and
check finite deductions from the three starting decisions. `Axis.decide` builds
the tree.

[LinePreferences](ReasonZFC/Diagrams/LinePreferences.lean),
[LineAgreement](ReasonZFC/Diagrams/LineAgreement.lean),
[FiniteTolerance](ReasonZFC/Diagrams/FiniteTolerance.lean),
[LineReadings](ReasonZFC/Diagrams/LineReadings.lean),
[FiniteApproach](ReasonZFC/Diagrams/FiniteApproach.lean),
[LineSeparation](ReasonZFC/Diagrams/LineSeparation.lean),
[LawfulLine](ReasonZFC/Diagrams/LawfulLine.lean) verify the laws on a line using
finite ratios. [PlacingLabels](ReasonZFC/Diagrams/PlacingLabels.lean),
[AvailableStops](ReasonZFC/Diagrams/AvailableStops.lean),
[ThreePointTest](ReasonZFC/Diagrams/ThreePointTest.lean) give placements on any
stock and `Axis.consistent`.

[PathPositions](ReasonZFC/Diagrams/PathPositions.lean),
[ReflectedIntervals](ReasonZFC/Diagrams/ReflectedIntervals.lean),
[SeparateIntervals](ReasonZFC/Diagrams/SeparateIntervals.lean),
[ThreeToFive](ReasonZFC/Diagrams/ThreeToFive.lean) give direct comparisons for
symmetric intervals. [MiddleQuestions](ReasonZFC/Diagrams/MiddleQuestions.lean),
[ForcedMatches](ReasonZFC/Diagrams/ForcedMatches.lean),
[AllTies](ReasonZFC/Diagrams/AllTies.lean) classify the necessary answers at a
fixed subject. [PathPrefix](ReasonZFC/Diagrams/PathPrefix.lean),
[UnreadIntervals](ReasonZFC/Diagrams/UnreadIntervals.lean) give two entire
intervals of alternatives omitted by any finite record (`Axis.wholeInterval`).
[ComparisonsInWriting](ReasonZFC/Diagrams/ComparisonsInWriting.lean) check the
readings of the closed formulas, with explicit classical cases for this last
step.

## Comparing Families of Rules

[Paper](../unworkable/comparing_families_of_rules.md)

[WritingPaths](ReasonZFC/Diagrams/WritingPaths.lean),
[ExceptionLists](ReasonZFC/Diagrams/ExceptionLists.lean),
[FiniteExceptions](ReasonZFC/Diagrams/FiniteExceptions.lean) encode addresses as
paths on three individuals and decide equality of finite rules.
[UnaskedReply](ReasonZFC/Diagrams/UnaskedReply.lean),
[AdaptiveReplies](ReasonZFC/Diagrams/AdaptiveReplies.lean),
[ComparingFamilies](ReasonZFC/Diagrams/ComparingFamilies.lean) separate local
tests from comparisons by singleton families, even for adaptive questioning.

[SublistsOfRules](ReasonZFC/Diagrams/SublistsOfRules.lean),
[PowerByRules](ReasonZFC/Diagrams/PowerByRules.lean),
[WhenPowerFits](ReasonZFC/Diagrams/WhenPowerFits.lean) construct finite power
sets and give the criterion `Power.anyReading` for arbitrary complete readings.
[NamingTheEmptyRule](ReasonZFC/Diagrams/NamingTheEmptyRule.lean),
[TwoDecoders](ReasonZFC/Diagrams/TwoDecoders.lean) prove the criterion for
removing the empty rule, with two examples.

[DiagonalTest](ReasonZFC/Diagrams/DiagonalTest.lean),
[MissingPattern](ReasonZFC/Diagrams/MissingPattern.lean) build and check the
finite diagonal deduction.
[ReadingExceptions](ReasonZFC/Diagrams/ReadingExceptions.lean),
[SingletonTests](ReasonZFC/Diagrams/SingletonTests.lean),
[FamilyOfTests](ReasonZFC/Diagrams/FamilyOfTests.lean),
[WrittenOverlap](ReasonZFC/Diagrams/WrittenOverlap.lean) recover arbitrary
written conditions by overlap tests, including the missed family for each
proposed comparison.

[ExtendComparison](ReasonZFC/Diagrams/ExtendComparison.lean),
[MenusOfTests](ReasonZFC/Diagrams/MenusOfTests.lean),
[SeveralComparisons](ReasonZFC/Diagrams/SeveralComparisons.lean) extend a given
method, handle any finite list of families and defeat any finite list of
methods. [TestedPowers](ReasonZFC/Diagrams/TestedPowers.lean),
[ImagesOfRules](ReasonZFC/Diagrams/ImagesOfRules.lean) check the formulas for
power sets, separation and images at the family level.

## Checking a Set Theory Proof with Collections

[Paper](../unworkable/checking_a_set_theory_proof.md)

- [ReadingVariables](ReasonZFC/Diagrams/ReadingVariables.lean),
  [ReadingSetFormulas](ReasonZFC/Diagrams/ReadingSetFormulas.lean) give the
  equality test by one permissible question and recover the formulas from their
  writings.
- [ProofInstructions](ReasonZFC/Diagrams/ProofInstructions.lean),
  [ProofSteps](ReasonZFC/Diagrams/ProofSteps.lean),
  [ReadDeduction](ReasonZFC/Diagrams/ReadDeduction.lean) reconstruct the
  deductions. [CertificateLetters](ReasonZFC/Diagrams/CertificateLetters.lean),
  [WriteDeduction](ReasonZFC/Diagrams/WriteDeduction.lean),
  [LogicalCertificates](ReasonZFC/Diagrams/LogicalCertificates.lean),
  [QuantifiedCertificates](ReasonZFC/Diagrams/QuantifiedCertificates.lean),
  [EqualityCertificates](ReasonZFC/Diagrams/EqualityCertificates.lean),
  [EveryDeduction](ReasonZFC/Diagrams/EveryDeduction.lean) prove the converse
  for every deduction, even across renamings.
- [ReadingSchemes](ReasonZFC/Diagrams/ReadingSchemes.lean),
  [ReadingAxioms](ReasonZFC/Diagrams/ReadingAxioms.lean),
  [ReadingPremises](ReasonZFC/Diagrams/ReadingPremises.lean),
  [SetProofChecker](ReasonZFC/Diagrams/SetProofChecker.lean) read the two
  schemes, the eight individual axioms and optional classical premises.
  [SetCheckerSoundness](ReasonZFC/Diagrams/SetCheckerSoundness.lean),
  [CheckingBothSides](ReasonZFC/Diagrams/CheckingBothSides.lean) establish
  conditional truth and the criterion for absence of contradictory certificates.
- [OnlyTheEmptySet](ReasonZFC/Diagrams/OnlyTheEmptySet.lean),
  [ThreeCitations](ReasonZFC/Diagrams/ThreeCitations.lean),
  [CitedPremises](ReasonZFC/Diagrams/CitedPremises.lean) prove that every
  successful proof of the first singleton cites Pairing, Power Set or Infinity.
  [SameInstructions](ReasonZFC/Diagrams/SameInstructions.lean),
  [CheckingAndDeriving](ReasonZFC/Diagrams/CheckingAndDeriving.lean) check the
  three certificates and connect proof checking to the finite obstruction in the
  calculus of writings and possible answers.
- [ZFCAudit](ZFCAudit.lean) also runs the checker on proofs, modified citations,
  scheme instances and out-of-scope variables.

## One Interpretation on Finite Writings

[Paper](../unworkable/one_interpretation_on_finite_writings.md)

- [ReplayingDeductions](ReasonZFC/Diagrams/ReplayingDeductions.lean),
  [OpenCases](ReasonZFC/Diagrams/OpenCases.lean),
  [FreshRenaming](ReasonZFC/Diagrams/FreshRenaming.lean),
  [FiniteRefutations](ReasonZFC/Diagrams/FiniteRefutations.lean),
  [EliminatingNewLetters](ReasonZFC/Diagrams/EliminatingNewLetters.lean) handle
  the initial denial, closing free letters, witnesses and counterexamples.
- [RelativeNegation](ReasonZFC/Diagrams/RelativeNegation.lean),
  [TwoExtensions](ReasonZFC/Diagrams/TwoExtensions.lean),
  [AllBrackets](ReasonZFC/Diagrams/AllBrackets.lean),
  [ProcessingAList](ReasonZFC/Diagrams/ProcessingAList.lean),
  [FiniteContinuations](ReasonZFC/Diagrams/FiniteContinuations.lean) prove that
  every request is reached under relative double negation, using finite lists of
  brackets and no numerical enumeration.
- [ConsequencesAtStates](ReasonZFC/Diagrams/ConsequencesAtStates.lean),
  [ClausesOfDecisions](ReasonZFC/Diagrams/ClausesOfDecisions.lean),
  [RelativeTruth](ReasonZFC/Diagrams/RelativeTruth.lean),
  [RelativeSoundness](ReasonZFC/Diagrams/RelativeSoundness.lean),
  [ACommonReading](ReasonZFC/Diagrams/ACommonReading.lean) connect the
  deductions from finite conditions to equality, membership and relative truth.
- [AllTheAxioms](ReasonZFC/Diagrams/AllTheAxioms.lean),
  [FiniteInputs](ReasonZFC/Diagrams/FiniteInputs.lean) prove completeness,
  compactness and the equivalence of consistency with a single common
  interpretation. The double-negation version needs no assumption of classical
  cases.
- [ClosingFreeLetters](ReasonZFC/Diagrams/ClosingFreeLetters.lean),
  [AskingForAProof](ReasonZFC/Diagrams/AskingForAProof.lean),
  [RecognizeOpenFormulas](ReasonZFC/Diagrams/RecognizeOpenFormulas.lean),
  [DecidingEachCondition](ReasonZFC/Diagrams/DecidingEachCondition.lean),
  [OrdinaryOnSigns](ReasonZFC/Diagrams/OrdinaryOnSigns.lean),
  [ProofCasesOnly](ReasonZFC/Diagrams/ProofCasesOnly.lean) restrict the case
  analysis needed to construct the ordinary model to existence of checked
  proofs.
- [NamingTheCommonReading](ReasonZFC/Diagrams/NamingTheCommonReading.lean)
  explains why the resulting external names need not give a membership test
  inside the model of the calculus of writings and possible answers.

## Choosing from Two Sets

[Paper](../unworkable/choosing_from_two_sets.md)

- [EqualityOfInputs](ReasonZFC/Diagrams/EqualityOfInputs.lean),
  [ChoicesForTwoInputs](ReasonZFC/Diagrams/ChoicesForTwoInputs.lean),
  [ChoosingFromAPair](ReasonZFC/Diagrams/ChoosingFromAPair.lean),
  [TwoInputsAndEquality](ReasonZFC/Diagrams/TwoInputsAndEquality.lean) obtain
  two linked outputs from a graph and, separately, from equality cases.
- [TwoSubsets](ReasonZFC/Diagrams/TwoSubsets.lean),
  [ReadingEachSubset](ReasonZFC/Diagrams/ReadingEachSubset.lean),
  [TheTwoAnswers](ReasonZFC/Diagrams/TheTwoAnswers.lean),
  [DecidingAFormula](ReasonZFC/Diagrams/DecidingAFormula.lean) turn one
  parameterized Separation instance and linked outputs into a case split on any
  formula.
- [OpenConsequences](ReasonZFC/Diagrams/OpenConsequences.lean),
  [CasesWithParameters](ReasonZFC/Diagrams/CasesWithParameters.lean),
  [RemovingClassicalCitations](ReasonZFC/Diagrams/RemovingClassicalCitations.lean)
  handle arbitrary parameters and prove the equivalence of the two ZFC readers.
- [ClassicalInsideTheModel](ReasonZFC/Diagrams/ClassicalInsideTheModel.lean),
  [WritingACaseSplit](ReasonZFC/Diagrams/WritingACaseSplit.lean),
  [CasesInAStructure](ReasonZFC/Diagrams/CasesInAStructure.lean) sharpen the
  consistency criterion, construct a concrete certificate with five citations
  and prove the equivalence for truth in a structure. [ZFCAudit](ZFCAudit.lean)
  runs the certificate for a split on Infinity and changes the Choice citation
  to check rejection.

## Reading Membership from Finite Names

[Paper](../unworkable/reading_membership_from_finite_names.md)

- [BatchesInside](ReasonZFC/Diagrams/BatchesInside.lean),
  [WhichBatches](ReasonZFC/Diagrams/WhichBatches.lean),
  [OutsiderOrEntry](ReasonZFC/Diagrams/OutsiderOrEntry.lean) compare the
  internally generated batches with the individual literal names.
- [ThreeKindsOfEntries](ReasonZFC/Diagrams/ThreeKindsOfEntries.lean),
  [TheBracketTable](ReasonZFC/Diagrams/TheBracketTable.lean),
  [AProposedReader](ReasonZFC/Diagrams/AProposedReader.lean),
  [ReadingOneRecord](ReasonZFC/Diagrams/ReadingOneRecord.lean) recover a bracket
  from membership questions using two markers.
- [SearchWithinABatch](ReasonZFC/Diagrams/SearchWithinABatch.lean),
  [EnoughNames](ReasonZFC/Diagrams/EnoughNames.lean),
  [ClosedNameTables](ReasonZFC/Diagrams/ClosedNameTables.lean),
  [LastNameStep](ReasonZFC/Diagrams/LastNameStep.lean),
  [WhatANameDenotes](ReasonZFC/Diagrams/WhatANameDenotes.lean) establish
  existence and correctness of the name search on literals without assuming
  standardness of all internal signs.
- [AQuestionForTheReader](ReasonZFC/Diagrams/AQuestionForTheReader.lean),
  [NoMembershipReader](ReasonZFC/Diagrams/NoMembershipReader.lean),
  [FormulasOnSigns](ReasonZFC/Diagrams/FormulasOnSigns.lean) construct the
  diagonal set and exclude every internal membership formula, with parameters
  allowed.
- [OtherSpellings](ReasonZFC/Diagrams/OtherSpellings.lean),
  [SpellingTables](ReasonZFC/Diagrams/SpellingTables.lean),
  [ReadingOtherCodes](ReasonZFC/Diagrams/ReadingOtherCodes.lean),
  [AnInternalCombiningRule](ReasonZFC/Diagrams/AnInternalCombiningRule.lean),
  [TheCommonModelCannotRead](ReasonZFC/Diagrams/TheCommonModelCannotRead.lean)
  exclude alternate codes with expressible assembly and apply the result to the
  common interpretation on writings.

## What Finite Collections Can Generate

[Paper](../unworkable/what_finite_collections_can_generate.md)

The namespace is `Diagrams.Reflection.Target.Generation`.

- [AddressesForLeaves](ReasonZFC/Diagrams/AddressesForLeaves.lean),
  [RecoveringSubtrees](ReasonZFC/Diagrams/RecoveringSubtrees.lean) encode trees
  of arbitrary depth by sets of paths with labels. `branchInj` recovers both
  inputs.
- [RulesForGeneration](ReasonZFC/Diagrams/RulesForGeneration.lean),
  [AFormulaForResults](ReasonZFC/Diagrams/AFormulaForResults.lean),
  [CombiningCertificates](ReasonZFC/Diagrams/CombiningCertificates.lean),
  [ReadingGeneratedObjects](ReasonZFC/Diagrams/ReadingGeneratedObjects.lean)
  express rule applications and tables in the language of sets.
  `System.Forced.reads` proves existence and uniqueness at every actual
  construction, even when a rule is partial or ambiguous on other inputs.
- [ASetBeyondTheRules](ReasonZFC/Diagrams/ASetBeyondTheRules.lean),
  [MoreStartingObjects](ReasonZFC/Diagrams/MoreStartingObjects.lean) give the
  missing set. `System.Forced.differs` exhibits a particular code distinguishing
  it from a construction. `System.beyond` allows any set of additional starting
  objects.
- [AnArbitraryStockOfPoints](ReasonZFC/Diagrams/AnArbitraryStockOfPoints.lean),
  [SpecifyingTheGroupingRule](ReasonZFC/Diagrams/SpecifyingTheGroupingRule.lean),
  [ALegalGroupingInterpretation](ReasonZFC/Diagrams/ALegalGroupingInterpretation.lean)
  apply this to the `Space.Built` grammar. `candidateOmission` takes a proposed
  structure with its own equality and a formula with parameters.
- [AlternativeGroupingRules](ReasonZFC/Diagrams/AlternativeGroupingRules.lean),
  [DecidingWhichRuleToUse](ReasonZFC/Diagrams/DecidingWhichRuleToUse.lean) let
  any finite list of rules supply the results, with no restriction on how a rule
  is selected. `Menu.omitted` is Theorem 1.

## A System of Answers for Every Pattern

[Paper](../unworkable/a_system_of_answers_for_every_pattern.md)

The namespace is `Diagrams.Reflection.Interval.Possibility`.

- [OneMovingPosition](ReasonZFC/Diagrams/OneMovingPosition.lean),
  [AveragingPositions](ReasonZFC/Diagrams/AveragingPositions.lean),
  [SpansOfAssignments](ReasonZFC/Diagrams/SpansOfAssignments.lean),
  [SettlingAnOrder](ReasonZFC/Diagrams/SettlingAnOrder.lean) prove that one
  outside quarter settles a pair of descriptions.
- [TwoQuestionsPerStage](ReasonZFC/Diagrams/TwoQuestionsPerStage.lean),
  [FixedEndpoints](ReasonZFC/Diagrams/FixedEndpoints.lean),
  [RetainingAnInterval](ReasonZFC/Diagrams/RetainingAnInterval.lean),
  [ReadingTheSelectedSide](ReasonZFC/Diagrams/ReadingTheSelectedSide.lean) prove
  permission and strictness for both questions at every step.
- [ChoosingTheQuarter](ReasonZFC/Diagrams/ChoosingTheQuarter.lean),
  [OneIntervalAtEachRequest](ReasonZFC/Diagrams/OneIntervalAtEachRequest.lean),
  [AnswersThatPersist](ReasonZFC/Diagrams/AnswersThatPersist.lean),
  [DecisionsOnEveryTriple](ReasonZFC/Diagrams/DecisionsOnEveryTriple.lean),
  [AllTheAnswersTogether](ReasonZFC/Diagrams/AllTheAnswersTogether.lean) assign
  every position a unique interval. Every preference eventually agrees with a
  finite calculation.
- [LawsOnFiniteQuestions](ReasonZFC/Diagrams/LawsOnFiniteQuestions.lean),
  [OneMarginForTheInterval](ReasonZFC/Diagrams/OneMarginForTheInterval.lean),
  [ACommonPerturbation](ReasonZFC/Diagrams/ACommonPerturbation.lean),
  [DistinguishingAllIndividuals](ReasonZFC/Diagrams/DistinguishingAllIndividuals.lean)
  verify all eight clauses of `Lawful` in `allLaws`. A common tolerance provides
  uniform witnesses for Stability and distinction of individuals.
- [AReaderOfComparisons](ReasonZFC/Diagrams/AReaderOfComparisons.lean),
  [RetrievingAnyBit](ReasonZFC/Diagrams/RetrievingAnyBit.lean),
  [ExactlyTheReadablePatterns](ReasonZFC/Diagrams/ExactlyTheReadablePatterns.lean)
  give the first reader, its precise depth and `patterns`, the equivalence of
  readability and individual case splits.
- [OnlyAFiniteBeginning](ReasonZFC/Diagrams/OnlyAFiniteBeginning.lean),
  [RealizingOneRecord](ReasonZFC/Diagrams/RealizingOneRecord.lean),
  [AnyRemainingPattern](ReasonZFC/Diagrams/AnyRemainingPattern.lean) give a
  finite placement and allow arbitrary changes to the tail. The last group below
  computes a bound from the requested comparisons alone.
- [StructuresOnWritings](ReasonZFC/Diagrams/StructuresOnWritings.lean),
  [AllFormulasOnOneSystem](ReasonZFC/Diagrams/AllFormulasOnOneSystem.lean),
  [AConditionalSystemForZFC](ReasonZFC/Diagrams/AConditionalSystemForZFC.lean),
  [QuestionsAboutProofExistence](ReasonZFC/Diagrams/QuestionsAboutProofExistence.lean),
  [TruthAndProofAreTwoQuestions](ReasonZFC/Diagrams/TruthAndProofAreTwoQuestions.lean)
  apply this construction to formula truth and proof existence.
  `sameRequirement`, `fixed`, `exactCondition` and `exactBoth` distinguish the
  conditional representation from an unconditional derivation.
- [AListOfComparisonResults](ReasonZFC/Diagrams/AListOfComparisonResults.lean),
  [FollowingOneBranch](ReasonZFC/Diagrams/FollowingOneBranch.lean),
  [WhichQuestionComesNext](ReasonZFC/Diagrams/WhichQuestionComesNext.lean),
  [AskingForTheSecondBit](ReasonZFC/Diagrams/AskingForTheSecondBit.lean)
  implement the first reader by following just the supplied branch and check the
  first three queries of an example by computation.
- [WritingAtAnAddress](ReasonZFC/Diagrams/WritingAtAnAddress.lean),
  [ComputingTheSecondaryReply](ReasonZFC/Diagrams/ComputingTheSecondaryReply.lean),
  [OneComparisonPerBit](ReasonZFC/Diagrams/OneComparisonPerBit.lean),
  [CalculatingTheNextQuestion](ReasonZFC/Diagrams/CalculatingTheNextQuestion.lean)
  implement the shorter reader. `Calculated.legal` and `Calculated.retrieves`
  prove its question count and correctness.
- [WhenAnOrderIsSettled](ReasonZFC/Diagrams/WhenAnOrderIsSettled.lean),
  [ADeadlineForEachQuestion](ReasonZFC/Diagrams/ADeadlineForEachQuestion.lean),
  [ARecordOfPatternBits](ReasonZFC/Diagrams/ARecordOfPatternBits.lean),
  [APlacementFromFiniteBits](ReasonZFC/Diagrams/APlacementFromFiniteBits.lean),
  [ACommonBoundForARecord](ReasonZFC/Diagrams/ACommonBoundForARecord.lean)
  compute a finite bound for a whole record and a placement from the first bits.
  See `Calculated.sameRecord` and `Calculated.finiteVersion`.

## Foundation and a Finite Record

[Paper](../unworkable/foundation_and_a_finite_record.md)

- [ReadingReplacement](ReasonZFC/Diagrams/ReadingReplacement.lean),
  [ReplacementWithParameters](ReasonZFC/Diagrams/ReplacementWithParameters.lean),
  [SwitchingMemberLists](ReasonZFC/Diagrams/SwitchingMemberLists.lean),
  [TheImageUnderAnExchange](ReasonZFC/Diagrams/TheImageUnderAnExchange.lean),
  [PairsAfterAnExchange](ReasonZFC/Diagrams/PairsAfterAnExchange.lean),
  [BothSchemesAfterAnExchange](ReasonZFC/Diagrams/BothSchemesAfterAnExchange.lean)
  check both schemes on the literal syntax, exchange member lists and recover
  the two coordinates of the new ordered pair.
- [TheNewGraphLanguage](ReasonZFC/Diagrams/TheNewGraphLanguage.lean),
  [ExchangingAGraph](ReasonZFC/Diagrams/ExchangingAGraph.lean),
  [ChoiceAfterAnExchange](ReasonZFC/Diagrams/ChoiceAfterAnExchange.lean),
  [AllButFoundation](ReasonZFC/Diagrams/AllButFoundation.lean) rebuild the
  Choice graph using the starting model's Choice sentence and prove
  `Exchange.keeps` for `Rest`, which lists the other target axioms.
- [TwoOldObjects](ReasonZFC/Diagrams/TwoOldObjects.lean),
  [AnExpressibleTransposition](ReasonZFC/Diagrams/AnExpressibleTransposition.lean),
  [OneSetIsItsOwnSingleton](ReasonZFC/Diagrams/OneSetIsItsOwnSingleton.lean),
  [ReturningToTheSameNames](ReasonZFC/Diagrams/ReturningToTheSameNames.lean),
  [PreservingAGivenSetOfNames](ReasonZFC/Diagrams/PreservingAGivenSetOfNames.lean)
  implement the swap and prove `Target.Rearrangement.preserve` for a model with
  arbitrary names and any old set of objects to protect.
- [PreservingAnInitialSegment](ReasonZFC/Diagrams/PreservingAnInitialSegment.lean),
  [KeepingTheAtomicAnswers](ReasonZFC/Diagrams/KeepingTheAtomicAnswers.lean),
  [AFiniteRecordWithoutFoundation](ReasonZFC/Diagrams/AFiniteRecordWithoutFoundation.lean),
  [CertificatesForFoundation](ReasonZFC/Diagrams/CertificatesForFoundation.lean)
  prove `Interval.Possibility.Modification.change`, `afterAnyRecord`, `noTest`
  and `foundationReport`. The theorem `conditional` takes consistency and the
  proof case splits as explicit hypotheses.

## Positive Evidence for Membership

[Paper](../unworkable/positive_evidence_for_membership.md)

- [MonotoneGraphRules](ReasonZFC/Diagrams/MonotoneGraphRules.lean),
  [UnfoldingAClosedRule](ReasonZFC/Diagrams/UnfoldingAClosedRule.lean),
  [ACertificateOnTwoNames](ReasonZFC/Diagrams/ACertificateOnTwoNames.lean),
  [PositiveColumnTests](ReasonZFC/Diagrams/PositiveColumnTests.lean),
  [FindingARecordWithCertificates](ReasonZFC/Diagrams/FindingARecordWithCertificates.lean)
  define positive evidence and build the least graph of a monotone rule. Two
  fixed sets turn negative tests into positive ones.
- [RecognizingCertifiedEntries](ReasonZFC/Diagrams/RecognizingCertifiedEntries.lean),
  [EnoughForOneCertifiedStep](ReasonZFC/Diagrams/EnoughForOneCertifiedStep.lean),
  [ACertifiedSearchTree](ReasonZFC/Diagrams/ACertifiedSearchTree.lean),
  [ObtainingTheNameOfANode](ReasonZFC/Diagrams/ObtainingTheNameOfANode.lean),
  [TwoCompetingCertificates](ReasonZFC/Diagrams/TwoCompetingCertificates.lean),
  [ACompetitionOnEveryPair](ReasonZFC/Diagrams/ACompetitionOnEveryPair.lean),
  [TheFirstSetAndItsComplement](ReasonZFC/Diagrams/TheFirstSetAndItsComplement.lean)
  prove `Target.Evidence.Search.noCertificates`. A nonstandard internal witness
  cannot change the conclusion.
- [ThreeIndependentSpellings](ReasonZFC/Diagrams/ThreeIndependentSpellings.lean),
  [WitnessesForAnAtomicClaim](ReasonZFC/Diagrams/WitnessesForAnAtomicClaim.lean)
  give `noVerification` and `noCandidate` for three independent coding
  conventions and an arbitrary presentation of the fragment.
- [AProgramOnWritings](ReasonZFC/Diagrams/AProgramOnWritings.lean),
  [ActionsRepresentedOnLiterals](ReasonZFC/Diagrams/ActionsRepresentedOnLiterals.lean),
  [TakingEitherPart](ReasonZFC/Diagrams/TakingEitherPart.lean),
  [EachProgramStep](ReasonZFC/Diagrams/EachProgramStep.lean),
  [TheTraceFormula](ReasonZFC/Diagrams/TheTraceFormula.lean),
  [CheckingAnActualRun](ReasonZFC/Diagrams/CheckingAnActualRun.lean),
  [NoPositiveProgram](ReasonZFC/Diagrams/NoPositiveProgram.lean) prove
  `Target.Evidence.Machine.relative` for programs with access to a pattern
  defined in the proposed model.
- [AHeadAndTwoTapeHalves](ReasonZFC/Diagrams/AHeadAndTwoTapeHalves.lean),
  [EncodingTapeInputs](ReasonZFC/Diagrams/EncodingTapeInputs.lean),
  [SimulatingEachTapeMove](ReasonZFC/Diagrams/SimulatingEachTapeMove.lean),
  [WritingTheInputTape](ReasonZFC/Diagrams/WritingTheInputTape.lean),
  [FinishingThePreparation](ReasonZFC/Diagrams/FinishingThePreparation.lean),
  [TransferringAnAcceptingRun](ReasonZFC/Diagrams/TransferringAnAcceptingRun.lean),
  [NoMachineForTheMembershipClaims](ReasonZFC/Diagrams/NoMachineForTheMembershipClaims.lean)
  prove `Tape.simulation` and `Tape.noDevice`. The audit runs the compiler on a
  tape with left, right and stationary moves.
- [ThePatternOutsideTheModel](ReasonZFC/Diagrams/ThePatternOutsideTheModel.lean)
  gives `Interval.Possibility.External.noRecognizer` and `outside` for systems
  decoding ZFC.

## Answers That Eventually Settle

[Paper](../unworkable/answers_that_eventually_settle.md)

The tests on finite files are in `Reflection.SetProof.Completion.Revision`. The
geometry is in `Reflection.Interval.Possibility.Approximate`.

1. [TheNamesInACondition](ReasonZFC/Diagrams/TheNamesInACondition.lean),
   [AnExecutableClosingOperation](ReasonZFC/Diagrams/AnExecutableClosingOperation.lean),
   [TestingTheClosedCondition](ReasonZFC/Diagrams/TestingTheClosedCondition.lean),
   [LookingInAFiniteFile](ReasonZFC/Diagrams/LookingInAFiniteFile.lean) close a
   condition and reduce its refutation to a question for the proof checker.
2. [PlansForProofQuestions](ReasonZFC/Diagrams/PlansForProofQuestions.lean),
   [AFileThatSuffices](ReasonZFC/Diagrams/AFileThatSuffices.lean),
   [WhatCanChangeAnAnswer](ReasonZFC/Diagrams/WhatCanChangeAnAnswer.lean),
   [AFiniteSupplyOfRevisions](ReasonZFC/Diagrams/AFiniteSupplyOfRevisions.lean)
   define the finite trees. `Plan.revisionBound` assigns different newly proved
   questions to the changes on nested files.
3. [ChoosingWithProofQuestions](ReasonZFC/Diagrams/ChoosingWithProofQuestions.lean),
   [APlanForOneBatch](ReasonZFC/Diagrams/APlanForOneBatch.lean),
   [ReachingTheRequestedAddress](ReasonZFC/Diagrams/ReachingTheRequestedAddress.lean),
   [SettledAnswersAndAcceptance](ReasonZFC/Diagrams/SettledAnswersAndAcceptance.lean),
   [ReadingTheLimitingRelation](ReasonZFC/Diagrams/ReadingTheLimitingRelation.lean),
   [OneAnswerForEveryFormula](ReasonZFC/Diagrams/OneAnswerForEveryFormula.lean)
   implement the witness construction. `exactRelative` proves the
   double-negation equivalence without a case hypothesis.
4. [AProposedFurtherSearch](ReasonZFC/Diagrams/AProposedFurtherSearch.lean),
   [AnsweringTheChallenge](ReasonZFC/Diagrams/AnsweringTheChallenge.lean),
   [SimultaneousAnswers](ReasonZFC/Diagrams/SimultaneousAnswers.lean),
   [APlanAtEveryAddress](ReasonZFC/Diagrams/APlanAtEveryAddress.lean),
   [IfTheCheckerAcceptsAContradiction](ReasonZFC/Diagrams/IfTheCheckerAcceptsAContradiction.lean),
   [AQuestionAboutOneName](ReasonZFC/Diagrams/AQuestionAboutOneName.lean)
   protect several trees against any proposed extension and distinguish the
   truth and proof addresses.
5. [TabulatingProvisionalBits](ReasonZFC/Diagrams/TabulatingProvisionalBits.lean),
   [PreparingTheRequiredAddresses](ReasonZFC/Diagrams/PreparingTheRequiredAddresses.lean),
   [APlacementForAnyFurtherSearch](ReasonZFC/Diagrams/APlacementForAnyFurtherSearch.lean),
   [EveryFiniteRecordEventually](ReasonZFC/Diagrams/EveryFiniteRecordEventually.lean),
   [OneSequenceOfFinitePlacements](ReasonZFC/Diagrams/OneSequenceOfFinitePlacements.lean)
   calculate a placement and define the sequence `trial` and the eventual weak
   relation `forecast`.
6. [FollowingAnEventualDirection](ReasonZFC/Diagrams/FollowingAnEventualDirection.lean),
   [WhatEventualDirectionsDecide](ReasonZFC/Diagrams/WhatEventualDirectionsDecide.lean),
   [WhenTwoSystemsAlwaysAgree](ReasonZFC/Diagrams/WhenTwoSystemsAlwaysAgree.lean),
   [FromBitStabilityToLawfulAnswers](ReasonZFC/Diagrams/FromBitStabilityToLawfulAnswers.lean),
   [ReadingTheEventualAnswers](ReasonZFC/Diagrams/ReadingTheEventualAnswers.lean)
   prove `totalIff`, `lawfulIff` and `forecastIff`. The case condition is
   necessary even for totality of this particular relation.
7. [TheFirstThreeRejections](ReasonZFC/Diagrams/TheFirstThreeRejections.lean),
   [TheAddressOfReflexivity](ReasonZFC/Diagrams/TheAddressOfReflexivity.lean),
   [ALegalQuestionForOneEquality](ReasonZFC/Diagrams/ALegalQuestionForOneEquality.lean),
   [OneComparisonAndConsistency](ReasonZFC/Diagrams/OneComparisonAndConsistency.lean),
   [TheTwoConditionsOnAnswers](ReasonZFC/Diagrams/TheTwoConditionsOnAnswers.lean),
   [WritingTheComparisonWithoutCalculations](ReasonZFC/Diagrams/WritingTheComparisonWithoutCalculations.lean)
   compute the first four bits. `selfTest` and `fixedQuestion` isolate
   consistency. `twoReadings` supplies both possible answers on other lawful
   systems.
8. [AChallengeAlongTheSequence](ReasonZFC/Diagrams/AChallengeAlongTheSequence.lean),
   [OnePlacementForTheWholeChallenge](ReasonZFC/Diagrams/OnePlacementForTheWholeChallenge.lean)
   compute one finite placement agreeing with every trial over a requested range
   on all bounded records. `challenge` has no proof-existence or consistency
   premise.

## Keeping All the Old Answers

[Paper](../unworkable/keeping_all_the_old_answers.md)

In `Reflection.Henkin.Drawing`,
[TheObstructionWithCompletions](ReasonZFC/Diagrams/TheObstructionWithCompletions.lean)
defines the additional premise `grants`. The theorem `holds` verifies it in the
term model. The theorem `Attempt.withCompletions` gives one finite obstruction
for joint, fixed and common-parameter translations using the grants. Classical
cases are explicit in the argument about proofs.

- [NumbersAndTablesInTheModel](ReasonZFC/Diagrams/NumbersAndTablesInTheModel.lean),
  [InternalCountingByIteration](ReasonZFC/Diagrams/InternalCountingByIteration.lean),
  [RepresentedNumericalValues](ReasonZFC/Diagrams/RepresentedNumericalValues.lean),
  [CalculationsOnClasses](ReasonZFC/Diagrams/CalculationsOnClasses.lean),
  [InductionAndQuantificationOnValues](ReasonZFC/Diagrams/InductionAndQuantificationOnValues.lean)
  prove the internal iteration rule, induction and quantification over
  represented values.
  [InternalSumsAndProducts](ReasonZFC/Diagrams/InternalSumsAndProducts.lean),
  [TheOrderOfInternalNumbers](ReasonZFC/Diagrams/TheOrderOfInternalNumbers.lean),
  [InternalProductInequalities](ReasonZFC/Diagrams/InternalProductInequalities.lean)
  verify the arithmetic used to calculate with them.
- [InternalPositionsAndSums](ReasonZFC/Diagrams/InternalPositionsAndSums.lean),
  [InternalSumsAndMidpoints](ReasonZFC/Diagrams/InternalSumsAndMidpoints.lean),
  [InternalPositiveGaps](ReasonZFC/Diagrams/InternalPositiveGaps.lean),
  [FormulasForInternalPositions](ReasonZFC/Diagrams/FormulasForInternalPositions.lean),
  [ApproachInBothDirections](ReasonZFC/Diagrams/ApproachInBothDirections.lean)
  give positions, regrouping and `Fraction.approach`.
  [AgreementInTheTermModel](ReasonZFC/Diagrams/AgreementInTheTermModel.lean),
  [StabilityMargins](ReasonZFC/Diagrams/StabilityMargins.lean) give the
  preference inequalities and a common tolerance for two subjects.
- [GrammarInTheTermModel](ReasonZFC/Diagrams/GrammarInTheTermModel.lean),
  [AuxiliaryTestsAtOneTag](ReasonZFC/Diagrams/AuxiliaryTestsAtOneTag.lean),
  [InductionOnTheGrammar](ReasonZFC/Diagrams/InductionOnTheGrammar.lean),
  [IdentificationsAndContributors](ReasonZFC/Diagrams/IdentificationsAndContributors.lean)
  read the internal grammar and prove the required induction principles.
  [NumberingAnInternalStock](ReasonZFC/Diagrams/NumberingAnInternalStock.lean),
  [AssigningInternalPositions](ReasonZFC/Diagrams/AssigningInternalPositions.lean),
  [UniquenessOfInternalPositions](ReasonZFC/Diagrams/UniquenessOfInternalPositions.lean),
  [InvarianceOfInternalPositions](ReasonZFC/Diagrams/InvarianceOfInternalPositions.lean)
  supply a numbering and give every formed description a unique position
  invariant under regrouping.
- [IterationAndParticipation](ReasonZFC/Diagrams/IterationAndParticipation.lean),
  [InternalAnswerRows](ReasonZFC/Diagrams/InternalAnswerRows.lean),
  [ComparisonsWithinOneRow](ReasonZFC/Diagrams/ComparisonsWithinOneRow.lean)
  prove all the comparison requirements for one row.
  [InterpretingAQuestion](ReasonZFC/Diagrams/InterpretingAQuestion.lean),
  [ReadingTheEightComparisonLaws](ReasonZFC/Diagrams/ReadingTheEightComparisonLaws.lean)
  verify the eight sentences in `Reading.laws`, including the joint check of
  Balance and Affinity, and prove `completed` for all internal stocks.
- [NumberingTermsInTheModel](ReasonZFC/Diagrams/NumberingTermsInTheModel.lean),
  [UniqueCodesInTheModel](ReasonZFC/Diagrams/UniqueCodesInTheModel.lean),
  [CreationAndSupport](ReasonZFC/Diagrams/CreationAndSupport.lean),
  [PreservingOldQuestions](ReasonZFC/Diagrams/PreservingOldQuestions.lean) use
  one numbering everywhere, prove freshness and preserve the question domain.
  [AllStocksTogether](ReasonZFC/Diagrams/AllStocksTogether.lean),
  [WritingCreationAndPersistence](ReasonZFC/Diagrams/WritingCreationAndPersistence.lean)
  prove that one table works at every stock and retains the old answers.
  [OrderingThreeNames](ReasonZFC/Diagrams/OrderingThreeNames.lean),
  [WritingTheFirstDecision](ReasonZFC/Diagrams/WritingTheFirstDecision.lean)
  show how to select a table giving any of the three answers on a chosen triple.

## One Scheme for Separation and Replacement

[Paper](../unworkable/one_scheme_for_separation_and_replacement.md)

The declarations are in `Reflection.SetProof.PartialImages` under
`ReasonProblem.Diagrams`.

- [TheDomainOfAPartialRule](ReasonZFC/Diagrams/TheDomainOfAPartialRule.lean),
  [TheSeparationInstanceForARelation](ReasonZFC/Diagrams/TheSeparationInstanceForARelation.lean),
  [RenamingDomainAndImage](ReasonZFC/Diagrams/RenamingDomainAndImage.lean),
  [SpecializingTheReplacementPremises](ReasonZFC/Diagrams/SpecializingTheReplacementPremises.lean),
  [UsingTheDefinedDomain](ReasonZFC/Diagrams/UsingTheDefinedDomain.lean),
  [KeepingExactlyTheSameOutputs](ReasonZFC/Diagrams/KeepingExactlyTheSameOutputs.lean),
  [AnImageOfTheOriginalDomain](ReasonZFC/Diagrams/AnImageOfTheOriginalDomain.lean),
  [TwoFormsOfReplacement](ReasonZFC/Diagrams/TwoFormsOfReplacement.lean) give
  deductions between the two forms of Replacement.
- [TheInputSetAsAnExtraParameter](ReasonZFC/Diagrams/TheInputSetAsAnExtraParameter.lean),
  [ReadingAPartialImage](ReasonZFC/Diagrams/ReadingAPartialImage.lean),
  [TheInputSetInSeparation](ReasonZFC/Diagrams/TheInputSetInSeparation.lean),
  [APartialIdentity](ReasonZFC/Diagrams/APartialIdentity.lean),
  [SeparationFromPartialImages](ReasonZFC/Diagrams/SeparationFromPartialImages.lean),
  [OneSchemeOrTwo](ReasonZFC/Diagrams/OneSchemeOrTwo.lean) cover the explicit
  place for the original set, the converse proof of Separation, and the
  interpretation at arbitrary assignments. See `useInput`, `recover`,
  `separate`, `partialAtAssignment`, `testAtAssignment` and `sameSchemes`.
- [ThreeFormatsForTheSchemes](ReasonZFC/Diagrams/ThreeFormatsForTheSchemes.lean),
  [CitationsUnderBinders](ReasonZFC/Diagrams/CitationsUnderBinders.lean),
  [PlansForIndividualMatrices](ReasonZFC/Diagrams/PlansForIndividualMatrices.lean),
  [LiftingACitationPlan](ReasonZFC/Diagrams/LiftingACitationPlan.lean),
  [ConvertingCitations](ReasonZFC/Diagrams/ConvertingCitations.lean) translate
  each citation with any number of bound parameters.
- [WritingConvertedPremises](ReasonZFC/Diagrams/WritingConvertedPremises.lean),
  [RewritingAllThePremises](ReasonZFC/Diagrams/RewritingAllThePremises.lean),
  [TranslatingAProofWriting](ReasonZFC/Diagrams/TranslatingAProofWriting.lean),
  [UsingOnlyPartialReplacement](ReasonZFC/Diagrams/UsingOnlyPartialReplacement.lean)
  give `Rewrite.translate` and `Rewrite.preserves`. The result covers every
  target and every proof writing. See `toPartial`, `toTotal`, `makeExplicit` and
  `makeImplicit`.
- [TheSameConsistencyQuestion](ReasonZFC/Diagrams/TheSameConsistencyQuestion.lean),
  [EightAxiomsAndOneScheme](ReasonZFC/Diagrams/EightAxiomsAndOneScheme.lean),
  [TestingTheSameInterpretation](ReasonZFC/Diagrams/TestingTheSameInterpretation.lean)
  give `oneQuestion`, `twoQuestions`, `shortProof`, `sameInterpretation`,
  `sameReading` and `shortCondition`. The last result uses the relative reading.
  For `ordinaryCondition` we assume cases on proof existence.

The audit runs proof conversions involving two parameters and a rule with no
outputs. The programs translate between local readers. PaperLib supplied a
convention for stating the schemes. No PaperLib module is a dependency.
