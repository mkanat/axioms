# Lean checks for the mathematics papers

[Papers](../README.md) · [Project](ReasonProblem.lean) ·
[Audit](ProblemAudit.lean)

The main project uses Mathlib and the
[space formalization](../../space/lean/ReasonSpace/README.md).
[Line](ReasonProblem/Line.lean) and
[LineComparison](ReasonProblem/Storage/LineComparison.lean) directly import
[ReasonComputation](../../computation/lean/README.md). The latter supplies the
comparison with the line computer used by
[Controller](ReasonProblem/Translation/Controller.lean),
[Format](ReasonProblem/Translation/Format.lean) and
[Single](ReasonProblem/Translation/Single.lean). The fixed device in `Single` is
used in two further comparisons.

- [Delivery](ReasonProblem/Translation/Delivery.lean),
  [Predictor](ReasonProblem/Translation/Predictor.lean),
  [Analysis](ReasonProblem/Translation/Analysis.lean) and
  [Participants](ReasonProblem/Translation/Participants.lean) connect
  calculations to their inputs and outputs.
- [Table](ReasonProblem/FiniteRecord/Table.lean) uses the device for numerical
  predicates. [Calculate](ReasonProblem/Recognition/Calculate.lean),
  [Replay](ReasonProblem/Recognition/Replay.lean) and
  [Device](ReasonProblem/Recognition/Device.lean) verify its use in controlling
  adaptive searches on the original input.

No result assumes an operation of Change.

A finite construction must finish, including the reasoning used to select its
steps. A proof can quantify over every finite expression and over all possible
complete systems. The audit below tracks dependencies. The difference between
these uses of reasoning is a question about the **statement** as well. A Lean
proof that a choice exists need give no instructions for making it.

## Running the checks

Use the pinned Lean toolchain in this directory.

```sh
lake exe cache get
lake build
lake test
find ReasonProblem -name '*.lean' -print | while read -r file; do
  module=$(printf '%s' "${file%.lean}" | tr / .)
  lake env leanchecker -v "$module" || exit 1
done
```

The audit checks every source file in `ReasonProblem/` against the modules being
tested. It examines each safe declaration, including private helpers and
generated rules, by its source module. Outside the strict core, it permits
dependencies on propositional extensionality, classical choice and quotient
soundness. The only unsafe code allowed in these modules is Lean's
implementation of constructor tags.

The strict check rejects **all** axiom dependencies. It also checks every
transitive source against the list at the beginning of
[ProblemAudit](ProblemAudit.lean). This includes Lean's basic logic and data
types, the logical rules for uniqueness and congruence, the space paper's
`Term`, `Regroup` and `Legal`, and the audited mathematics declarations. It
excludes `Nat`, `Int`, `Rat`, `Real`, `Set` and `Quot` even when they would
introduce no axioms. These restrictions govern dependencies of the verified
results. The test runner uses ordinary counters.

The source list `ambientFiles` identifies the modules allowed to include results
outside the strict namespaces. In those modules strict names are still checked.
In every other module only parser, macro and pretty-printing definitions for the
specified notations can fall outside the strict check. The audit fails if a
source file is missing from the imports, if a theorem outside the strict core
appears in an unlisted module, or if a listed exception goes unused.

The main aggregate rejects imports of the three creation-history comparison
modules. Import `ReasonProblem.Stages` explicitly for those comparisons. The
audit includes them, and checks for a dependency on histories in all other
modules. It also excludes the board operations of the computation paper. These
checks do not by themselves justify hypotheses in theorem statements. The
following proofs address the starting data and the difference between giving an
answer in each case and selecting them all.

## Starting conditions and assumptions

- [Mean](ReasonProblem/Formation/Mean.lean) and
  [Regroup](ReasonProblem/Formation/Regroup.lean) prove invariance directly
  under the space paper's rules of regrouping.
  [Numeral](ReasonProblem/Formation/Numeral.lean), `usable` and `exact`, and
  [Inscription](ReasonProblem/Formation/Inscription.lean), `written` and
  `same_writing`, supply legality and exact correspondence. They use the
  arithmetic of finite writing before any claim about participants.
- [Start](ReasonProblem/Formation/Start.lean) uses the space paper's
  continuation theorem. See `Ready`, `whenever`, `from_any` and `from_nothing`.
  It gives the actual three distinct roles, preserves all earlier answers and
  checks the readers and both proof tests on the resulting stage.
- [Problems](ReasonProblem/Foundations/Problems.lean) gives `groups`, `compare`,
  `row`, `fixed` and `overlap` for attainable states.
  [Choice](ReasonProblem/Foundations/Choice.lean) proves `choice_iff`, `one_iff`
  and `finite_uniform`. [Facts](ReasonProblem/Foundations/Facts.lean) proves
  `must_differ` for finite tests and `unused` for empty answers.
- [Objects](ReasonProblem/Foundations/Objects.lean) proves `graph`, `canonical`,
  `operation`, `representatives`, `realized` and `anonymous`.
  [Records](ReasonProblem/Foundations/Records.lean) proves `definition`,
  `split`, `letters`, `follows`, `unrestricted` and `for_tests`.

The proofs in `Answers` and `Formation` are in the strict core. The results in
`Start` include the ambient space laws.

## What Do the Axioms Supply?

[Paper](../what_the_axioms_supply.md)

The declarations in the `Ground` namespace are in the strict core. Two files in
the same directory, `Opaque` and `Stage`, use the space laws in the `Presence`
namespace. The comparison in `Translation.Participants` is checked separately.

- [Language](ReasonProblem/Ground/Language.lean) defines `Build`, `Evaluate` and
  `Sentence` on the space paper's expressions. The audit checks that `Sentence`
  uses the actual operations and never refers to `Current.Count` or the earlier
  semantics. [Data](ReasonProblem/Ground/Data.lean) supplies `counts`, `texts`,
  `local_laws` and `assign`.
- [Expressions](ReasonProblem/Ground/Expressions.lean) gives `formed`, `occurs`
  and `computes`. [Quantifiers](ReasonProblem/Ground/Quantifiers.lean) proves
  `evaluate` for a general range.
  [Interpretation](ReasonProblem/Ground/Interpretation.lean) proves
  `application`, `meaning`, `realized`, `independent` and `regroup`.
- [Convention](ReasonProblem/Ground/Convention.lean) proves `criterion`, the
  exact condition for changing notation with parameters.
  [Overlap](ReasonProblem/Ground/Overlap.lean) gives `overlap`, `actual_three`
  and `always_no`. [Examples](ReasonProblem/Ground/Examples.lean) gives
  `disjoint`, `separate`, `merged` and `harmless`.
  [Minimum](ReasonProblem/Ground/Minimum.lean) gives `harmful` and `minimum`.
- [Normal](ReasonProblem/Ground/Normal.lean) proves `canonical` and `criterion`
  for all descriptions on two labels. [Reader](ReasonProblem/Ground/Reader.lean)
  proves `decoded`, `recognizes`, `reject` and `both_roles`.
  [Labels](ReasonProblem/Ground/Labels.lean) transfers the readings and the
  execution guarantee to any distinct assignment of the written labels.
- [Scope](ReasonProblem/Ground/Scope.lean) proves `sound`, `comprehension`,
  `truth_at`, `missing`, `boundary` and `still_missing`.
  [Execution](ReasonProblem/Ground/Execution.lean) proves `direct` and
  `classical_run` with the postcondition `Meets` on the actual input and output.
- [Opaque](ReasonProblem/Ground/Opaque.lean) proves `classify`, `exact_roles`
  and `agreement_on_labels` with one shared reading by Similarity.
  [Stage](ReasonProblem/Ground/Stage.lean) gives `output`, `missed`, `from_any`
  and `from_nothing`.
- [Participants](ReasonProblem/Translation/Participants.lean) proves
  `checked_direct` and `checked_classical` and supplies the common device in
  `one_device`. See `Common` for the quantifiers, `OnTerms` for the input and
  output, and `Device.Stops` in [Single](ReasonProblem/Translation/Single.lean)
  for the run on the fixed table after extraction.

The additional execution tests compare all 1,446 two-label descriptions of depth
at most three with a calculation in eighths. They also check the two readings of
a regrouped three and reject a repeated pair, a foreign label and malformed
marks.

For §7.4 see the
[logical implications and symbolic trials](#what-can-three-individuals-say-about-infinity)
below. The proofs distinguish a condition in the surrounding logic, a supplied
yes-or-no pattern and a record of decisions.

## Why Does Induction Work?

[Paper](../why_induction_works.md)

- [Contribution](ReasonProblem/Logic/Contribution.lean) proves `follow`,
  `removal`, `induction_rule` and `exact_range` for any proposed designation
  satisfying the stated local conditions on current participants.
- [Roles](ReasonProblem/Logic/Roles.lean) tests every proposed pair and question
  after substitution. [Recognize](ReasonProblem/Logic/Recognize.lean) and
  [Realize](ReasonProblem/Logic/Realize.lean) check a supplied description. See
  `accepts_iff`, which includes legality, and `example_inputs`.
- [Attach](ReasonProblem/Logic/Attach.lean) derives induction from reading an
  expression and proves the two recursion equations and uniqueness.
  [TransferInduction](ReasonProblem/Logic/TransferInduction.lean) gives a second
  justification via contributions and checks `illegal_extension`.
- [Spelling](ReasonProblem/Logic/Spelling.lean) preserves the two roles on
  current labels. [Arithmetic](ReasonProblem/Logic/Arithmetic.lean) proves
  `commute`, `commute_times`, `distribute` and computes a positive gap or
  equality with `compare`.

### Direct proofs by regrouping

- [Slots](ReasonProblem/Rewriting/Slots.lean),
  [Arrange](ReasonProblem/Rewriting/Arrange.lean) and
  [Fractions](ReasonProblem/Rewriting/Fractions.lean) prove `undo`, `arrange`
  and `criterion` on equal-depth expansions.
  [Compare](ReasonProblem/Rewriting/Compare.lean) gives `equivalent_iff`,
  `legal_iff` and `normalized`.
  [Questions](ReasonProblem/Rewriting/Questions.lean) gives `allowed_iff`,
  `preserves` and `preserved`.
- [Evidence](ReasonProblem/Rewriting/Evidence.lean) and
  [Descent](ReasonProblem/Rewriting/Descent.lean) prove `respects`, `removal`
  and `stops` for arbitrary individual names.
  [Induction](ReasonProblem/Rewriting/Induction.lean) proves `induction_rule`,
  `exact_range` and `realized` without assuming decidable equality.
- [Recognize](ReasonProblem/Rewriting/Recognize.lean) proves `limit` and
  `accepts_iff`. [Names](ReasonProblem/Rewriting/Names.lean) proves `reflect`,
  `accepted` and `reads` under arbitrary distinct assignments.
  [Labels](ReasonProblem/Rewriting/Labels.lean) instantiates all the name
  comparisons. [Limits](ReasonProblem/Rewriting/Limits.lean) checks `omitting`
  and `one_test`.

These proofs, along with Attach, Spelling and Arithmetic, pass the strict check.
[Link](ReasonProblem/Rewriting/Link.lean) compares this result to the earlier
proofs on the space paper's weighted interpretation. See `same_result`,
`agreement`, `match_numeral` and `started`.

### Induction on the writing

- [Structural](ReasonProblem/Logic/Structural.lean) proves that the claims
  admitted by every solution are exactly those satisfying every preserved
  property. See `solution`, `exact_iff` and `induction_iff`. A circular
  justification fails this test in `no_extra_step`. Theorem `settled_iff`
  identifies the effect of requiring every trial to settle every claim.
- [Finished](ReasonProblem/Logic/Finished.lean) specializes this argument to the
  space paper's written expressions and legal instructions. See
  `written_induction`, `made_induction`, `is_legal` and `legal_induction_iff`.
  The audit checks all dependencies of both modules. The only recursors allowed
  are for logical connectives, existential quantification, falsehood and
  equality. The proof quantifies over arbitrary predicates.
- [FinishedComparison](ReasonProblem/Logic/FinishedComparison.lean) verifies
  `nested` on any two distinct individuals using the earlier proof that
  regrouping preserves occurrence. The comparisons `all_terms` and `paper_iff`
  use the original induction rules on `Term` and `Legal` respectively. The audit
  tracks these dependencies separately.

## What Can an Arithmetic Proof Do?

[Paper](../arithmetic_proofs.md)

- [Syntax](ReasonProblem/Logic/Syntax.lean) checks scope and substitution.
  [Meaning](ReasonProblem/Logic/Meaning.lean) has separate `truth_sub` and
  `supports_sub` results. [Substitution](ReasonProblem/Logic/Substitution.lean)
  transforms entire proofs.
- [Book](ReasonProblem/Logic/Book.lean) gives the proof rules and `sound`.
  [Consequence](ReasonProblem/Logic/Consequence.lean) proves the requirements
  for each logical operation in terms of derivability. The two translations in
  [Source](ReasonProblem/Logic/Source.lean) establish `same_theorems`.
- [Program](ReasonProblem/Logic/Program.lean) defines the finite target code.
  [Execution](ReasonProblem/Logic/Execution.lean) constructs finite runs,
  including application of retained bodies. See `run` and `correct`.
- [Compile](ReasonProblem/Logic/Compile.lean) proves `supplies` for every proof.
  [Extraction](ReasonProblem/Logic/Extraction.lean) proves `execute` and
  `decides`. [Examples](ReasonProblem/Logic/Examples.lean) contains
  `commuteProof`, `halfProof` and `parity`.
  [InputOutput](ReasonProblem/Logic/InputOutput.lean) proves `from_source` on
  supplied descriptions.
- [Language](ReasonProblem/Reading/Language.lean),
  [Steps](ReasonProblem/Reading/Steps.lean) and
  [Check](ReasonProblem/Reading/Check.lean) verify the reader on arbitrary
  writing. [Layout](ReasonProblem/Reading/Layout.lean) encodes it in two marks.
  [Extract](ReasonProblem/Reading/Extract.lean) proves `accepts_exactly` and
  `works` for extraction from the proposed proof.
- [Inscription](ReasonProblem/Storage/Inscription.lean) encodes all strings as
  legal Collections. [Question](ReasonProblem/Storage/Question.lean) and
  [Read](ReasonProblem/Storage/Read.lean) check each Similarity question.
  [Coverage](ReasonProblem/Storage/Coverage.lean) proves `minimum` and
  `read_every`. [Proof](ReasonProblem/Storage/Proof.lean) proves `total` and
  `exact_derivability` on current participants.

The same strict checks apply to Script, Written and Reading. The comparison with
current participants uses the ordinary space audit. Executable tests in
ProblemAudit compare three extracted programs at 101 inputs and read a complete
written proof back into a working halving program.

## What Does a Classical Proof Give Us?

[Paper](../what_classical_proofs_give.md)

- [Syntax](ReasonProblem/Classical/Syntax.lean) specifies `PA` and `change`.
  [Stability](ReasonProblem/Classical/Stability.lean) supplies `remove`.
  [Transfer](ReasonProblem/Classical/Transfer.lean) translates proofs under
  local conditions, including induction.
- [Negative](ReasonProblem/Classical/Negative.lean) proves `PA.carry` for every
  substitution and answer formula. `consistency` is a consequence of the earlier
  soundness theorem. [Equivalence](ReasonProblem/Classical/Equivalence.lean)
  proves the converse by classical derivations of both directions.
- [Decisions](ReasonProblem/Classical/Decisions.lean) constructs the direct
  proofs of decision. [Recover](ReasonProblem/Classical/Recover.lean) builds
  both conversions. [Conclusion](ReasonProblem/Classical/Conclusion.lean)
  recovers goals with a universal prefix and supplies `execute` and `valid_run`.
- [Read](ReasonProblem/Classical/Read.lean) verifies the classical reader.
  [Requests](ReasonProblem/Classical/Requests.lean) proves `unchanged`,
  `compiles`, `exactly` and `works`.
  [Choice](ReasonProblem/Classical/Choice.lean) builds a PA proof of choice
  between one and zero for any formula and extracts the answer for elementary
  formulas. These modules are in the strict audit.
- [Collection](ReasonProblem/Classical/Collection.lean) uses the space
  interpretation to prove `source_check`, `source_complete` and the equivalent
  tests with the unchanged direct checker.

## Computing with Three Individuals

[Paper](../reading_and_writing_collections.md)

- [Stack](ReasonProblem/Storage/Stack.lean) proves `put`, `top` and `read_pop`
  for arbitrary mixtures of reads and writes.
- [Endpoint](ReasonProblem/Foundations/Endpoint.lean) proves `allowed` and
  `atStart_iff` for the initial question even when the reference is A.
  [Tally](ReasonProblem/Formation/Tally.lean) gives `extra` and `tally_iff`.
  [Open](ReasonProblem/Foundations/Open.lean) proves `total_number`, `opened`
  and `rejected` for every reference formed from A and B.
- [Prefix](ReasonProblem/Storage/Prefix.lean) proves `end_scan` and
  `unique_scan`, including explicit mismatch.
  [Controller](ReasonProblem/Storage/Controller.lean) proves `equivalent` and
  `cannot_lose` for any finite table.
- [LineComparison](ReasonProblem/Storage/LineComparison.lean) uses the existing
  compilation theorem. See `exact_run`, `final_row`, `universal` and `on_three`.
  The audit checks the comparison's dependencies.
- [Minimum](ReasonProblem/Storage/Minimum.lean) proves `no_reader` with only two
  individuals, and `cannot_interchange` for any fixed pairing expression.

## Which Finite Selections Can We Make?

[Paper](../finite_membership.md)

- [Order](ReasonProblem/Finite/Order.lean) defines order by the remainder and
  proves induction with smaller inputs.
  [Digits](ReasonProblem/Finite/Digits.lean) runs the halving proof and proves
  `rebuild`, `smaller`, `exact_answers` and `induction`.
- [Build](ReasonProblem/Finite/Build.lean) combines proved programs.
  [Question](ReasonProblem/Finite/Question.lean) computes comparisons and
  membership. [Select](ReasonProblem/Finite/Select.lean) and
  [Search](ReasonProblem/Finite/Search.lean) give `fromAnswers` and bounded
  quantification. [Laws](ReasonProblem/Finite/Laws.lean) proves `subset_le`,
  `in_power` and `no_infinity`.
- [Key](ReasonProblem/Finite/Key.lean) and
  [Graph](ReasonProblem/Finite/Graph.lean) give both directions of the
  correspondence for ordered pairs and finite tables. See `read_graph`,
  `from_table` and the programs `fetch` and `relation`.
- [Choice](ReasonProblem/Finite/Choice.lean) proves `finite_code`, `replacement`
  and `unrestricted_separation`. [Uniform](ReasonProblem/Finite/Uniform.lean)
  proves the uniform equivalences and constructs tables from proofs.
  [Formula](ReasonProblem/Finite/Formula.lean) compiles bounded formulas and
  proves `exact_filter` for actual runs.

The audit requires all of Quantity, Selection, Instructions and BoundedQuestion
to have no axiom dependencies and no references to Lean natural numbers.
[Comparison](ReasonProblem/Finite/Comparison.lean) separately proves agreement
with the numerical interpretation used in the earlier paper.

## How Far Must a Rule Look?

[Paper](../how_far_must_a_rule_look.md)

- [Observe](ReasonProblem/Rules/Observe.lean) transforms the instructions.
  [Local](ReasonProblem/Rules/Local.lean) proves `tracks` by induction at all
  reply kinds and gives `fixed_run` on supplied programs.
- [Bounds](ReasonProblem/Rules/Bounds.lean) transforms programs into programs on
  bounds. [Uniform](ReasonProblem/Rules/Uniform.lean) combines the two
  transformations in `modulus` and `uniform`.
  [Limit](ReasonProblem/Rules/Limit.lean) proves `no_modulus_reader` and
  `unbounded`.
- [Range](ReasonProblem/Rules/Range.lean) computes the exact range and gives a
  maximizing input. [Least](ReasonProblem/Rules/Least.lean) proves `exact_run`
  for the shortest sufficient prefix.
- [Weave](ReasonProblem/Rules/Weave.lean) and
  [Quantify](ReasonProblem/Rules/Quantify.lean) eliminate quantified binary
  variables. See `solve_ok`, `same_truth`, `gives_row`, `missing` and
  `unbounded_exists`.
- [Arguments](ReasonProblem/Rules/Arguments.lean) and
  [TwoSorts](ReasonProblem/Rules/TwoSorts.lean) translate formulas by
  `same_meaning` and prove `closed_under_definitions`.
  [Evidence](ReasonProblem/Rules/Evidence.lean) checks `positive`, `negative`
  and the alternating example `contrary_record`.

Observe, Majorant, BinaryRule, Quantify and Arity must pass the zero-axiom check
without using Lean natural numbers.
[Comparison](ReasonProblem/Rules/Comparison.lean) uses conventional number and
set quantification only in the separate interpretation `comparison` and
`full_answer`.

## Analysis by Finite Requests

[Paper](../analysis_by_finite_requests.md)

- [Ratio](ReasonProblem/Approximation/Ratio.lean),
  [Precision](ReasonProblem/Approximation/Precision.lean) and
  [Write](ReasonProblem/Approximation/Write.lean) derive ratio operations and
  their programs.
- [Names](ReasonProblem/Approximation/Names.lean) proves `checks` and
  `certified`. [Order](ReasonProblem/Approximation/Order.lean),
  [Sum](ReasonProblem/Approximation/Sum.lean),
  [Product](ReasonProblem/Approximation/Product.lean) and
  [Reciprocal](ReasonProblem/Approximation/Reciprocal.lean) implement and verify
  the operations on names.
- [Crossing](ReasonProblem/Approximation/Crossing.lean) proves `root_square` and
  `unique_root` for every name.
  [Irrational](ReasonProblem/Approximation/Irrational.lean) proves
  `separate_ratio` by descent.
- [Limit](ReasonProblem/Approximation/Limit.lean) proves `exact_requirement`.
  [Locate](ReasonProblem/Approximation/Locate.lean) proves `exact_conditions`.
  [Supremum](ReasonProblem/Approximation/Supremum.lean) and
  [Witness](ReasonProblem/Approximation/Witness.lean) distinguish `bounded_iff`,
  `witness_iff` and `rising_iff`.
- [Optimize](ReasonProblem/Approximation/Optimize.lean) proves `Family.least`
  and `Family.attained_at_precision`.
  [Obstruction](ReasonProblem/Approximation/Obstruction.lean) proves
  `no_estimate` and `no_settling_bound` for readers of terms.

The zero-axiom and no-`Nat` checks cover Quantity, Ratio and Measure. The
separate execution tests run the square root and row optimization programs.

## Signed Quantities

[Paper](../signed_quantities.md)

- [Order](ReasonProblem/Signed/Order.lean),
  [Product](ReasonProblem/Signed/Product.lean) and
  [Reciprocal](ReasonProblem/Signed/Reciprocal.lean) prove the signed arithmetic
  laws, including `Same.mul`, `Nonzero.independent` and `divide`.
- [Parts](ReasonProblem/Signed/Parts.lean) and
  [Error](ReasonProblem/Signed/Error.lean) give `split_parts` and `Close.part`.
  [Limit](ReasonProblem/Signed/Limit.lean) preserves the original rate in
  `no_loss`. [Supremum](ReasonProblem/Signed/Supremum.lean) proves `signed_iff`.
  [Points](ReasonProblem/Signed/Points.lean) gives the rational approximator.
- The separate comparison [Balance](ReasonProblem/Interpret/Balance.lean) proves
  `eq_balance`, `value_mul`, `value_inverse` and `least` for the usual reals.
  [Coverage](ReasonProblem/Interpret/Coverage.lean) proves `coverage` and
  `covers_cut`.

## Finite Evidence and Computation

[Paper](../finite_evidence_and_computation.md)

- [Program](ReasonProblem/Interpreter/Program.lean) constructs the bounded
  interpreter. [Simulate](ReasonProblem/Interpreter/Simulate.lean) proves
  `run_ok` for arbitrary typed executions.
  [Diagonal](ReasonProblem/Interpreter/Diagonal.lean) proves `no_decision`,
  `no_universal` and `no_depth`.
  [Certificates](ReasonProblem/Interpreter/Certificates.lean) proves `run_iff`.
- [Clauses](ReasonProblem/Derivation/Clauses.lean) and
  [Closure](ReasonProblem/Derivation/Closure.lean) prove `Rules.exact`.
  [Typing](ReasonProblem/Derivation/Typing.lean),
  [Sound](ReasonProblem/Derivation/Sound.lean) and
  [Complete](ReasonProblem/Derivation/Complete.lean) generate exactly the
  well-typed programs. [Universal](ReasonProblem/Derivation/Universal.lean)
  supplies a total enumeration, `universal` and `no_single`.
- [Output](ReasonProblem/Translation/Output.lean) compiles actual runs to
  partial recursive programs.
  [Primitive](ReasonProblem/Translation/Primitive.lean) implements primitive
  recursion in the other direction.
  [Certificates](ReasonProblem/Translation/Certificates.lean) proves
  `exact_graph` and `total_graph`, with `select_report` for nonunique answers.
- [Controller](ReasonProblem/Translation/Controller.lean) proves
  `Implementation.exact` and `all_programs` for a single table on any three
  current individuals.
- [Interpreter](ReasonProblem/Foundations/Interpreter.lean) proves `with_run`
  for typed programs and data.
  [Selection](ReasonProblem/Foundations/Selection.lean) and
  [Dispatch](ReasonProblem/Foundations/Dispatch.lean) give a single check for
  those programs and for all certificate searches, with `computed`, `specified`,
  `sound` and `succeeds`.
- [Marks](ReasonProblem/Foundations/Marks.lean) and
  [Unwind](ReasonProblem/Foundations/Unwind.lean) give `read_print` and
  `reads_iff`. See [Format](ReasonProblem/Translation/Format.lean) for the
  comparison of these two-mark data with the controller's input and output.
  [Single](ReasonProblem/Translation/Single.lean) proves `single`, `runs`,
  `finds` and `exactly`. The initial tag and the program index remain fixed.
- [Delivery](ReasonProblem/Translation/Delivery.lean) connects both proof
  checkers with actual runs of the same device. See `from_direct`,
  `from_classical` and `from_any_universe`. The audit imports the controller
  comparison separately and checks the route through both readers and halving
  inscriptions.

## Limits of Increasing Sequences

[Paper](../limits_of_increasing_sequences.md)

- [Search](ReasonProblem/Series/Search.lean) constructs the terms.
  [Prefix](ReasonProblem/Series/Prefix.lean) proves `name_iff` without assuming
  a search always yields a decision. [Rate](ReasonProblem/Series/Rate.lean)
  proves `rate_iff` and `witness_iff`.
  [Equivalent](ReasonProblem/Series/Equivalent.lean) proves `certificates`.
- [Delay](ReasonProblem/Derivation/Delay.lean) proves `known` and `no_rate` for
  the same sequence. [Separate](ReasonProblem/Derivation/Separate.lean) gives
  `checkedReplies` and `outside`.
  [Candidates](ReasonProblem/Series/Candidates.lean) gives `no_estimates` by the
  second diagonal argument.
- [Occurrence](ReasonProblem/Translation/Occurrence.lean) proves
  `classification` and `all_searches`.
  [Delay](ReasonProblem/Translation/Delay.lean) proves `known_limit` for
  ordinary convergence. [Strict](ReasonProblem/Translation/Strict.lean) proves
  `extra_function` and `strict`. [Limit](ReasonProblem/Translation/Limit.lean)
  proves `specker` for one specified sequence.

The direct proofs in Measure, Simulate, Derivation and Thirds pass both the
zero-axiom and no-`Nat` checks. [Direct](ReasonProblem/Direct.lean) also rejects
imports of Interpret or Translation in the direct development. Conventional
arithmetic, the real line and ordinary computability enter those comparisons
separately.

## What Can Arithmetic Ask?

[Paper](../what_arithmetic_can_ask.md)

- [Congruence](ReasonProblem/Coding/Congruence.lean) and
  [Row](ReasonProblem/Coding/Row.lean) prove `Matches.least`, `At.unique`,
  `correction`, `selector` and `row`. [Double](ReasonProblem/Coding/Double.lean)
  supplies the logical rules needed for the negative translation at a finite
  bound or with pointwise decisions.
- [Formula](ReasonProblem/Coding/Formula.lean) constructs ordinary arithmetic
  formulas. Every `States` carries `exactAt` and `negativeAt`.
  [Iteration](ReasonProblem/Coding/Iteration.lean) and
  [Lookups](ReasonProblem/Coding/Lookups.lean) describe iteration, pairing,
  projections and finite membership.
- [Table](ReasonProblem/Coding/Table.lean) describes finite positive rule tables
  when their fields have arithmetic descriptions.
  [Execution](ReasonProblem/Coding/Execution.lean) applies this to `Run`.
  [Valid](ReasonProblem/Coding/Valid.lean) proves `sound` and `unique`.
  [Derive](ReasonProblem/Coding/Derive.lean) proves the converse for every run.
- [Universal](ReasonProblem/Coding/Universal.lean) gives `Execution.exact`,
  `Names.label` and `Names.compiled`.
  [Certificates](ReasonProblem/Coding/Certificates.lean) applies the result to
  arbitrary certificates, searches and rule tables.
- [Diagonal](ReasonProblem/Coding/Diagonal.lean) gives a specific arithmetic
  formula, a finite test of positive instances, and `omission`, an index
  computed from any sound negative check.
  [Limits](ReasonProblem/Coding/Limits.lean) gives `classically`, `translated`,
  `no_direct` and both comprehension obstructions.
  [Truth](ReasonProblem/Coding/Truth.lean) proves `affirmed`, `denied` and `gap`
  for the individual instances.

The `Digits` and `Describe` namespaces are in the strict dependency audit. The
separate `FormulaSize` test in [ProblemAudit](ProblemAudit.lean) expands and
counts the two formulas.

## Truth and Proof on Collection Numerals

[Paper](../truth_and_proof.md)

- [Spelling](ReasonProblem/Proofs/Spelling.lean) and
  [Unique](ReasonProblem/Proofs/Unique.lean) give scopes and unique codes.
  [Traversal](ReasonProblem/Proofs/Traversal.lean),
  [Walk](ReasonProblem/Proofs/Walk.lean),
  [Under](ReasonProblem/Proofs/Under.lean) and
  [Operations](ReasonProblem/Proofs/Operations.lean) verify the numerical
  programs for substitution, including the change of scope under a binder.
- [Judgment](ReasonProblem/Proofs/Judgment.lean) and
  [Rules](ReasonProblem/Proofs/Rules.lean) specify a table for the classical
  calculus. [Syntax](ReasonProblem/Proofs/Syntax.lean),
  [Initial](ReasonProblem/Proofs/Initial.lean) and
  [Sound](ReasonProblem/Proofs/Sound.lean) justify accepted entries.
  [Formation](ReasonProblem/Proofs/Formation.lean),
  [Pages](ReasonProblem/Proofs/Pages.lean) and
  [Complete](ReasonProblem/Proofs/Complete.lean) give the converse. See
  `proof_iff` for the exact statement.
- [Program](ReasonProblem/Proofs/Program.lean), `exactly`, tests candidates for
  proofs of denials. [Incompleteness](ReasonProblem/Proofs/Incompleteness.lean),
  `independent`, `direct` and `no_inscription`, applies it to produce a specific
  true sentence and exclude proofs on either side.
  [Collection](ReasonProblem/Proofs/Collection.lean), `neither`, transfers this
  to the checks on current participants.
- [Truth](ReasonProblem/Proofs/Truth.lean) describes provability in arithmetic,
  then proves `diagonal` and `no_truth`.
  [Negative](ReasonProblem/Proofs/Negative.lean) proves `no_negative_truth`.
  [Representation](ReasonProblem/Proofs/Representation.lean) extends the
  obstruction to other systems of names with `no_other` and `no_checked_names`.

The strict audit covers `Numbering`. The final transfer in `Inscription` uses
the existing space formalization.

## Which Programs Name a Number?

[Paper](../which_programs_name_a_number.md)

- [Repair](ReasonProblem/Approximation/Repair.lean) gives `keep`, `valid` and
  `fixed_iff`. [Correct](ReasonProblem/Approximation/Correct.lean) and
  [Parameters](ReasonProblem/Approximation/Parameters.lean) provide the
  instructions and preservation of literal replies.
  [Binary inputs](ReasonProblem/Rules/Repair.lean),
  [Arguments](ReasonProblem/Approximation/Arguments.lean) and
  [Signed correction](ReasonProblem/Signed/Correction.lean) give
  `maximum_bound`, `within_requested`, `signed_sufficient` and `recovers_value`.
- [Label](ReasonProblem/Foundations/Label.lean),
  [Failure](ReasonProblem/Approximation/Failure.lean) and
  [Validity](ReasonProblem/Approximation/Validity.lean) supply `special`,
  `no_failure`, `characterizes` and `misses`.
  [Independent](ReasonProblem/Approximation/Independent.lean) proves
  `exact_zero`, `meaning_valid`, `independent` and `no_direct`.
- [Catalogue](ReasonProblem/Derivation/Catalogue.lean) and
  [List](ReasonProblem/Approximation/List.lean) give `total`, `every_name` and
  `actual`. [Omit](ReasonProblem/Approximation/Omit.lean) and
  [Gap](ReasonProblem/Approximation/Gap.lean) give `different`, `no_list` and
  `no_direct`. These results belong to the strict core.
- [Analysis](ReasonProblem/Translation/Analysis.lean) proves `all_inputs` on
  present participants, using the separate implementation comparison.

## Quantifying over Written Questions

[Paper](../quantifying_over_written_questions.md)

- [Writing](ReasonProblem/Questions/Writing.lean) and
  [Formula](ReasonProblem/Questions/Formula.lean) define the two
  interpretations. [Substitution](ReasonProblem/Questions/Substitution.lean)
  proves `substitute` and `extensional`.
  [Comprehension](ReasonProblem/Questions/Comprehension.lean) proves `compiled`
  and `basic_adequate`. [Arguments](ReasonProblem/Questions/Arguments.lean)
  proves `exactly` and `completed` with both parameter rows on the input.
- [Deduction](ReasonProblem/Questions/Deduction.lean) proves `sound` and
  `consistent`. [Rename](ReasonProblem/Questions/Rename.lean) and
  [Transform](ReasonProblem/Questions/Transform.lean) give `specializeAt`.
  [Negate](ReasonProblem/Questions/Negate.lean) and
  [Transfer](ReasonProblem/Questions/Transfer.lean) give `stable`, `witnessOf`,
  `translate` and `consequence`.
  [Arithmetic](ReasonProblem/Questions/Arithmetic.lean) gives `fromBook` and
  `fromPA`.
- [Ink](ReasonProblem/Questions/Ink.lean),
  [Lines](ReasonProblem/Questions/Lines.lean),
  [Steps](ReasonProblem/Questions/Steps.lean) and
  [Verify](ReasonProblem/Questions/Verify.lean) prove `restored`,
  `same_theorems`, `inscribe_ok`, `roundtrip` and `exact_range`. See also
  [Tests](ReasonProblem/Questions/Tests.lean).
  [Participants](ReasonProblem/Questions/Participants.lean) proves `produced`,
  `exactly` and `from_any`. This last module uses the ordinary space
  interpretation. The other results in `Questions` are in the strict core.

## Can We Write a Question about Truth?

[Paper](../a_question_about_truth.md)

- [Define](ReasonProblem/Questions/Define.lean) carries the arithmetic text of
  every clause. [Calculate](ReasonProblem/Questions/Calculate.lean) gives
  `expression` and `calculation`. [Clause](ReasonProblem/Questions/Clause.lean)
  gives `formula` and `requirements`.
- [Rows](ReasonProblem/Questions/Rows.lean) constructs `table` and proves
  `built` and `forced`. [Check](ReasonProblem/Questions/Check.lean) proves
  `agrees_on`. [Truth](ReasonProblem/Questions/Truth.lean) proves `sentence`,
  `omitted` and `boundary`.
- [Boundary](ReasonProblem/Questions/Boundary.lean) proves `uniform` and
  `coincide` for any adequate range.
  [Extension](ReasonProblem/Questions/Extension.lean) constructs a larger
  adequate range. [Least](ReasonProblem/Questions/Least.lean) proves `minimum`,
  `strict` and `conditional_iff`.
  [Independent](ReasonProblem/Questions/Independent.lean) proves
  `independent_conditional` in both calculi.
  [Dual](ReasonProblem/Questions/Dual.lean) gives `independent_delta` for the
  version using two existential formulas.

## Mathematics from Collections

[Paper](../mathematics_from_creation.md)

- [Objects](ReasonProblem/Objects.lean) proves the factorization and uniqueness
  results in §2. See `operation`, `canonical`, `least` and `overlap`.
- [Consequence](ReasonProblem/Consequence.lean) checks §3. `conservative`
  quantifies over every predicate on old situations. `complete` and `follows`
  concern finite Boolean formulas.
- [Numerals](ReasonProblem/Numerals.lean) checks distinctness at every use of
  Collection and proves cancellation, uniqueness, recursion and closure under
  addition and multiplication. [Current](ReasonProblem/Current.lean) checks the
  arithmetic bijection and its realization on any two present individuals.
- [NumeralQuestion](ReasonProblem/NumeralQuestion.lean) checks every
  intermediate pairing, Participation and the answer to the comparison in §4.3.
  See `make`, `legal_question`, `compare` and `search`.
- [Direct](ReasonProblem/Direct.lean) fails the build if these constructions,
  ratios or the evidence results import the history or finite set developments.
- [Generation](ReasonProblem/Generation.lean) checks the exact role of finite
  generation in induction. See also the
  [counting proofs](#counting-before-space).
- [FiniteSets](ReasonProblem/FiniteSets.lean) constructs membership on count
  codes and checks the laws in §§5–6, through `no_infinity`.
  [Collapse](ReasonProblem/Collapse.lean) proves `categorical`, verifies
  `instance_laws`, constructs the ordinals and checks `example_table`.
- [PresentDiagram](ReasonProblem/PresentDiagram.lean) proves `diagram` in §5.3.
  All names use one pair of distinct current individuals.
- [Effective](ReasonProblem/Effective.lean) proves primitive recursiveness for
  membership, pairing, bounded selection, union and power set.
  [Line](ReasonProblem/Line.lean) applies the comparison theorem to give
  `on_line` for one fixed book and all inputs.

## What Changes at Infinity?

[Paper](../what_changes_at_infinity.md)

- [FirstSuccess](ReasonProblem/FirstSuccess.lean) proves `exact_index` and
  `same_prefix` for the search in §1. The parameter used to construct examples
  occurs only in the proof.
- [LineTests](ReasonProblem/LineTests.lean) proves `settles` for every
  permissible comparison along those examples.
  [Bounded](ReasonProblem/Bounded.lean) proves `bounded_iff` for arbitrary
  adaptive finite trees, `parity` for the two-control loop and `unbounded` for
  its task.
- [FiniteRule](ReasonProblem/FiniteRule.lean) gives the executable rational
  predictor in §2.2. See `predict_ok`, `meaning`, `keep_all` and `finite_rule`.
  The real parameter is used to verify the predictor and show the failure of
  finite refutation.
- [Spelling](ReasonProblem/Prediction/Spelling.lean) and
  [Fold](ReasonProblem/Prediction/Fold.lean) give the input convention and
  `Scheme.computes` for each choice of three leaf programs and a pair program.
  [Check](ReasonProblem/Prediction/Check.lean) proves `check_question` for
  arbitrary spellings. [Read](ReasonProblem/Prediction/Read.lean) compiles it.
- [Sign](ReasonProblem/Prediction/Sign.lean) and
  [Program](ReasonProblem/Prediction/Program.lean) give the predictor. See
  `answers`, `covers`, `denied`, `execution` and `finished`.
  [Index](ReasonProblem/Prediction/Index.lean) and
  [Search](ReasonProblem/Prediction/Search.lean) prove `includes`, `indexed`,
  `progress`, `finds`, `continues` and `first_hit`. All of `Prediction` is in
  the strict core. `Check` uses a finite program run and, for a permitted
  question, one truthful weak answer.
- [Forecast](ReasonProblem/Translation/Forecast.lean) compares the result to the
  rational test in `agree`. [Survey](ReasonProblem/Translation/Survey.lean)
  instantiates the answer relation in each completion. See `certificate`,
  `both_behaviors` and `no_decision`.
  [Predictor](ReasonProblem/Translation/Predictor.lean) proves `one_predictor`
  for both input conventions, with the same table and index on every triple. The
  observation in `Check` is separate from the table.
- [Decision](ReasonProblem/Decision.lean) checks `replay`, `necessary` and
  `impossible` for adaptive strategies with arbitrary state and input access
  through the given questions.
- [Patterns](ReasonProblem/Patterns.lean) proves `all_patterns`, `single_code`,
  `boolean_closed`, `simple_prefix`, `parity_omitted`, `no_list` and `russell`.
- [Transfer](ReasonProblem/Transfer.lean) defines terms, formulas and both
  interpretations. `transfer` compares truth under all assignments.
  `comprehension` uses predicates available to the surrounding logic.
- [SmallModel](ReasonProblem/SmallModel.lean) constructs the countable family,
  proves `elementary` for all formulas with finite lists of parameters and
  exhibits an omitted predicate in `proper`. The choice used by `select` is
  semantic.
- [Ratios](ReasonProblem/Ratios.lean) verifies the integer and rational
  operations on descriptions. [Cuts](ReasonProblem/Cuts.lean) proves `lub`
  directly by union before `real_line` compares with Mathlib's reals. `read_cut`
  and `unnameable` distinguish the availability of rational questions from the
  availability of a countable system of names.
- [Evidence](ReasonProblem/Evidence.lean) proves the rules for finite evidence
  and the unique observable implication. See `unique_implication` and `dense`.
- [StabilitySearch](ReasonProblem/StabilitySearch.lean) proves `terminates`,
  `late` and `no_finite_list` on three individuals.
- [Completions](ReasonProblem/Completions.lean) proves `sample`, `possibility`,
  `necessity`, `too_many` and `failure`. The catalogue in `sample` is fixed
  before selecting the completions.

## When Is Search Bounded?

[Paper](../when_is_search_bounded.md)

All nine modules use the surrounding proof language. They work with the actual
permissible questions and complete systems of the space paper.

- [Completion](ReasonProblem/Possibility/Completion.lean) and
  [Separation](ReasonProblem/Possibility/Separation.lean) give
  `Settles.complete_iff` and `Settles.stability`. See `tests` and `from_drawing`
  for the two fixed substitutions. In `Settles.separation_of_tests`, one
  successful Stability trial supplies alternatives the two individuals rank
  differently.
- [Selection](ReasonProblem/Possibility/Selection.lean), `select`, and
  [Consistency](ReasonProblem/Possibility/Consistency.lean), `fixed_bounds` and
  `consistent_iff`, use infinite reasoning to select weak directions.
  [Examples](ReasonProblem/Possibility/Examples.lean) checks both failures of
  uniformity and a table that settles but fails Stability.
- [Uniformity](ReasonProblem/Possibility/Uniformity.lean), `cover_iff`,
  [Strategies](ReasonProblem/Possibility/Strategies.lean), `Ends.replay`, and
  [Bounds](ReasonProblem/Possibility/Bounds.lean), `runs_iff`, characterize
  uniform bounds for arbitrary comparison strategies.
  [Records](ReasonProblem/Possibility/Records.lean) gives `records` and `runs`
  for the space paper's finite records. Here the only search needed to witness a
  failure is `Scan.seek` on a single permissible question.

## What Can Three Individuals Say About Infinity?

[Paper](../possible_answers.md)

The proof uses the space paper's complete systems. The reader itself is checked
in the strict core.

- [Reader](ReasonProblem/Possibility/Reader.lean) gives the finite instructions.
  [Legal](ReasonProblem/Possibility/Legal.lean), `ready`, checks every path, and
  [Decode](ReasonProblem/Possibility/Decode.lean), `cost` and `recovered`, gives
  the exact count and recovers the pattern.
- [Intervals](ReasonProblem/Possibility/Intervals.lean), `excluded`, and
  [Signs](ReasonProblem/Possibility/Signs.lean), `margin` and `settles`, give
  the rational argument. [Answers](ReasonProblem/Possibility/Answers.lean),
  `predict_ok` and `strict`, connects it with the written expressions.
  [Systems](ReasonProblem/Possibility/Systems.lean), `stable`, `separation` and
  `system`, constructs the complete system in the proof. The audit checks the
  route through these results and excludes forward representation and the
  earlier theorem about all patterns from the decoding argument.
- [Dependence](ReasonProblem/Possibility/Dependence.lean) gives `finite_record`
  and `evidence` in opposite directions.
  [Cover](ReasonProblem/Possibility/Cover.lean) proves `subfamily`.
- [Predicates](ReasonProblem/Possibility/Predicates.lean), `realizes_all`,
  `least` and `all_completions`, proves the comparison with full second-order
  semantics. [Sentences](ReasonProblem/Possibility/Sentences.lean) supplies the
  interpretation on legal participants and the exact `truth_clause`.
  [Forcing](ReasonProblem/Possibility/Forcing.lean) proves `possible`,
  `unwritten`, `not_forced` and `no_test` on actual sentence codes.
- [Representation](ReasonProblem/Possibility/Representation.lean) proves
  `constant_iff`, `excluded_middle`, `selection` and `all_iff` in the strict
  core. The implications take a general reader and a range of allowed systems.
  [Predicates](ReasonProblem/Possibility/Predicates.lean) applies them to the
  actual reader. `realizes_patterns` uses `retrieve` without the classical
  conversion `pattern`. See `representation_iff` and `logical_consequences` for
  the application to Theorem 1. The application inherits the classical
  dependencies of the original proof.
- [Symbolic](ReasonProblem/Possibility/Symbolic.lean) separates two uses of the
  same numeral. In the strict core `Writing.written` verifies the execution of
  the two trials and `Writing.cases_on_rows` proves excluded middle for bounded
  formulas on finite rows. In the proof over all systems
  `Symbolic.forced_iff_recorded` applies to records of final replies only.
  `Symbolic.same_truth`, `bounded_cases`, `decides`, `witness` and
  `comprehension` use the bounded search of
  [Quantify](ReasonProblem/Rules/Quantify.lean). For a formula and a trial
  numeral, `written_definition` relates execution of the compiled program to
  both interpretations and to a single lawful system. The audit rejects a
  dependency on `realizes_all` or the conversion `pattern` here. It also runs
  the trial programs and checks two opposite existential witnesses.
  `Symbolic.unbounded` distinguishes the two ranges with one unbounded number
  quantifier. `Symbolic.omitted` exhibits a missing pattern for every proposed
  list of names indexed by numerals.

## Sets from Possible Answers

[Paper](../sets_from_possible_answers.md)

The `Diagrams` namespace is in the strict core. A label is a Collection numeral.
A name consists of an arrow predicate on labels, its induction test and a root.
Equality of values is expressed by a relation throughout.

[ProblemAudit](ProblemAudit.lean) separately follows the dependencies of every
non-notation declaration in these files. Its additional check permits the
Collection syntax, the numeral, finite arithmetic and its written proof
language, the comparison and coding of numerals, and the named spelling and
legality checks used for Collection levels. Outside these it allows only Lean's
initial language and the two-argument equality rule `congrArg₂`. The strict
check rejects even a transitive use of a Lean axiom. In particular no theorem
about Euclidean representation or about a completed real line enters these
proofs.

- [Equality](ReasonProblem/Diagrams/Equality.lean) proves `extensionality` and
  `induction`. [Assembly](ReasonProblem/Diagrams/Assembly.lean) proves
  `assembled`, `empty_set`, `pairing`, `in_union` and `separation`.
- [Infinity](ReasonProblem/Diagrams/Infinity.lean) proves `old_membership`,
  `infinity`, `least_inductive` and `every_subset`.
  [Subsets](ReasonProblem/Diagrams/Subsets.lean) proves `escape` and `no_power`
  without excluded middle. [Minima](ReasonProblem/Diagrams/Minima.lean) proves
  `power_iff` with classical case distinction explicit.
- [Functions](ReasonProblem/Diagrams/Functions.lean) verifies Kuratowski pairs
  and graphs. [Choice](ReasonProblem/Diagrams/Choice.lean) proves `foundation`,
  `select`, `choice` and `countable`. The latter supplies an internal graph
  injecting each set into the natural numbers.
- [Replacement](ReasonProblem/Diagrams/Replacement.lean) proves `from_bound`,
  `replacement_iff` and `all_iff`. The last theorem concerns arbitrary invariant
  relations in the proof. [Formulas](ReasonProblem/Diagrams/Formulas.lean)
  checks invariance for first-order formulas, `separation_scheme`,
  `replacement_scheme` and `Reader.truth`.
  [Reader](ReasonProblem/Diagrams/Reader.lean) checks the interpretation by a
  reader representing all predicates. See `check`, `link_iff`, `member_iff` and
  `covers`.
- [Systems](ReasonProblem/Diagrams/Systems.lean) proves `represented`,
  `set_language`, `sentence`, `every_predicate` and `missing_subset` for any
  reader with the stated representation property. The reader takes a proposition
  at each position. It uses no selection of Boolean values. All the diagram
  modules are strictly audited. The proof of the reader property in the appendix
  and the proof of simultaneous selection in
  [Can We Choose All the Presentations?](../choosing_presentations.md) are
  written arguments.

## Does the Flexibility of Collections Give Us Power Sets?

[Paper](../power_sets_from_possible_answers.md)

The namespace `ReasonProblem.Diagrams.Extended` uses the same strict dependency
check as the diagrams. `Cases` abbreviates the hypothesis that for every
proposition either it or its negation holds. No axiom supplies this hypothesis.
It is explicit at the uses of classical reasoning. The reader encoding in §2.2
is a written proof. The following checks start with the old diagram predicates.

- [Sequence](ReasonProblem/Diagrams/Sequence.lean) checks finite lists and
  `finite_witnesses`. [Descriptions](ReasonProblem/Diagrams/Descriptions.lean)
  defines the grammar with indices for the two restrictions on entries and
  arguments. [Inclusion](ReasonProblem/Diagrams/Inclusion.lean) defines `Sub`,
  `Eqv` and `Inside`. See `Sub.trans`, `Sub.push` and `inside_congr`.
  [Height](ReasonProblem/Diagrams/Height.lean) proves `finite_test`, replacing
  the definition by closure under the comparison rules with a fixed number of
  applications of `Local` for the particular inputs.
- [Rules](ReasonProblem/Diagrams/Rules.lean) proves the membership clauses.
  [Fresh](ReasonProblem/Diagrams/Fresh.lean) checks `abundant` and `small_list`.
  [Marked](ReasonProblem/Diagrams/Marked.lean) proves `marked_escape`.
  [Avoidance](ReasonProblem/Diagrams/Avoidance.lean) proves `avoid`. In the
  final case it removes one varying member to distinguish proposed subsets.
  [Powers](ReasonProblem/Diagrams/Powers.lean) proves `complete`, `ext` and
  `power_set` with `Cases`. The quantifier over subsets has no height bound.
- [MoreSets](ReasonProblem/Diagrams/MoreSets.lean) proves `pairing`, `unite`,
  `infinity`, `induction` and `foundation`. The last takes `Cases`.
  [OrderedPairs](ReasonProblem/Diagrams/OrderedPairs.lean) verifies both slots
  of each ordered pair. [ChoiceGraph](ReasonProblem/Diagrams/ChoiceGraph.lean)
  proves `choice` with `Cases`, combining the old graph and finitely many
  further pairs. The conclusion requires a graph in the interpretation.
- [Failures](ReasonProblem/Diagrams/Failures.lean) proves `separate_old`,
  `no_separation`, `singleton_function` and `no_singletons`.
  [Layers](ReasonProblem/Diagrams/Layers.lean) proves `descends` and
  `no_layers`. [Iteration](ReasonProblem/Diagrams/Iteration.lean) proves
  `iterate_ordinal` and `no_bound_on_iterates`.
  [IterationFormula](ReasonProblem/Diagrams/IterationFormula.lean) verifies the
  translation into first-order syntax and proves `Internal.no_bounds_scheme`
  with `Cases`.
- [Unconditional](ReasonProblem/Diagrams/Unconditional.lean) checks
  `omega_exact`, `power_exact`, `successive_powers`, `all_iterates` and
  `no_container` with **no case hypothesis**. The first level is the old natural
  numbers. Each next level is an actual power set of its predecessor in the
  enlarged interpretation.
- [CollectionLevels](ReasonProblem/Diagrams/CollectionLevels.lean) proves
  `collection_step` for a writing on any two distinct individuals. See also
  `numbers`, `spelling_iff`, `same_level` and `misses_level`. A `Count` is a
  written term on two roles satisfying the numeral grammar. The separate
  comparison with Lean's natural numbers in `Current` plays no part in this
  proof.

## Can We Keep Power Set and Separation Together?

[Paper](../combining_power_set_and_separation.md)

The namespace `ReasonProblem.Diagrams.Coding` is strictly audited. None of these
proofs takes a choice or excluded-middle hypothesis.

- [Diagonal](ReasonProblem/Diagrams/Diagonal.lean) proves `omission` and
  `obstruction` using the actual syntax of a single Separation instance.
  [Translation](ReasonProblem/Diagrams/Translation.lean) defines the source
  language, its interpretation and its translation.
  [Faithful](ReasonProblem/Diagrams/Faithful.lean) proves `Frame.truth` by
  matching arguments one at a time.
- [CodingTests](ReasonProblem/Diagrams/CodingTests.lean) builds the two
  formulas. [NoFaithful](ReasonProblem/Diagrams/NoFaithful.lean) proves
  `Presentation.detects`, `reads` and `omitted` assuming the numeral test is
  expressible. [Codes](ReasonProblem/Diagrams/Codes.lean) begins its derivation
  from just validity and incidence.
  [CodeRows](ReasonProblem/Diagrams/CodeRows.lean) proves `Codes.runs`, `last`,
  `trace_iff`, `restrict_rows` and `finite_rows`. The table can be blank after
  the requested numeral. No source of earlier decisions is used.
- [SourceTests](ReasonProblem/Diagrams/SourceTests.lean) and
  [NumeralSyntax](ReasonProblem/Diagrams/NumeralSyntax.lean) construct the
  numeral test. [NoCoding](ReasonProblem/Diagrams/NoCoding.lean) verifies
  `Codes.query_iff`, `no_separation` and `missing`.
  [BoundedTests](ReasonProblem/Diagrams/BoundedTests.lean) checks all the
  quantifier bounds in `no_limited_separation`.
- [OldPart](ReasonProblem/Diagrams/OldPart.lean) transfers bounded formulas and
  verifies the numeral and subset requirements for an extension of diagrams.
  [TripleTests](ReasonProblem/Diagrams/TripleTests.lean) and
  [Tables](ReasonProblem/Diagrams/Tables.lean) supply bounded numerical tests by
  means of old triples. [Extension](ReasonProblem/Diagrams/Extension.lean) gives
  `Scheme.obstruction` and `Scheme.no_extension`. The input `Scheme` describes
  the proposed coding with a fixed formula for its domain and one for
  membership. `Context.pack` proves the finite parameter step.
- [AddTests](ReasonProblem/Diagrams/AddTests.lean) constructs the numeral tests
  even for an initial vocabulary without them. See `unchanged`,
  `Scheme.incompatibility` and `Scheme.no_joint_interpretation`.

## Can Reasoning About All Answers Prove ZFC?

[Paper](../limits_of_proofs_about_possible_answers.md)

In `ReasonProblem.Diagrams.Reflection` the proof system is deeply embedded. The
only constructors of `Use` start with the fixed list of rules, project a part,
supply an actual sign or apply a rule to a matching prior mark. There is no
constructor for a Lean proof of the meaning of a claim. The calculus includes
comprehension as a deliberate upper bound.

- [Forks](ReasonProblem/Diagrams/Forks.lean) gives `Sign.present` and
  `Sign.exact_label`. [ClosedRules](ReasonProblem/Diagrams/ClosedRules.lean) and
  [RuleLanguage](ReasonProblem/Diagrams/RuleLanguage.lean) check rule transfer
  and `Rules.says`. [SelfQuestion](ReasonProblem/Diagrams/SelfQuestion.lean)
  builds the actual formula and proves `fixed`.
  [Inspection](ReasonProblem/Diagrams/Inspection.lean) proves `actual`,
  `Copy.reflect` and `unmarked`.
- [SymbolRules](ReasonProblem/Diagrams/SymbolRules.lean) and
  [SlotRules](ReasonProblem/Diagrams/SlotRules.lean) write the constructors and
  slot patterns. [RewriteBook](ReasonProblem/Diagrams/RewriteBook.lean) and
  [ProofBook](ReasonProblem/Diagrams/ProofBook.lean) give the whole list of
  rules, `Raw.calculus`.
- [StableTest](ReasonProblem/Diagrams/StableTest.lean),
  [ReadSigns](ReasonProblem/Diagrams/ReadSigns.lean) and
  [CheckMarks](ReasonProblem/Diagrams/CheckMarks.lean) give a constructive
  reading of raw marks. [CheckLetters](ReasonProblem/Diagrams/CheckLetters.lean)
  and [CheckRewrite](ReasonProblem/Diagrams/CheckRewrite.lean) check
  substitution. [CheckInference](ReasonProblem/Diagrams/CheckInference.lean) and
  [CheckPrinciples](ReasonProblem/Diagrams/CheckPrinciples.lean) finish
  soundness and prove `Raw.consistent`.
- [ProofReading](ReasonProblem/Diagrams/ProofReading.lean) and
  [MissingProof](ReasonProblem/Diagrams/MissingProof.lean) prove
  `Raw.inspection`, `gap`, `no_proof`, `unavailable` and `no_denial`. These last
  two rule out proofs of specific formulas in the object calculus.
- [LocalTables](ReasonProblem/Diagrams/LocalTables.lean),
  [CombineTables](ReasonProblem/Diagrams/CombineTables.lean) and
  [Trace](ReasonProblem/Diagrams/Trace.lean) prove `Generation.total`,
  `uniqueAt`, `carry` and `one_trace`. These are semantic transfer lemmas. The
  arithmetic construction of truth tables and the proof transformation of
  Theorem 1 are written arguments. The
  [later Lean proof](#a-finite-obstruction-to-interpreting-zfc) checks the full
  conclusion by a different argument.

## Writing the Space Axioms as Formulas

[Paper](../writing_the_space_axioms.md)

The grammar of the space paper, formulas about it and the proof checker have
separate jobs. All are in `ReasonProblem.Diagrams.Reflection`.

- [ParticipantGrammar](ReasonProblem/Diagrams/ParticipantGrammar.lean) gives the
  actual finite rules.
  [GrammarReading](ReasonProblem/Diagrams/GrammarReading.lean) proves the five
  equivalences with finite derivability.
  [LegalStock](ReasonProblem/Diagrams/LegalStock.lean) and
  [CurrentStock](ReasonProblem/Diagrams/CurrentStock.lean) check the individual
  labels, support and fresh names.
- [SpaceLanguage](ReasonProblem/Diagrams/SpaceLanguage.lean) and
  [SpaceAxioms](ReasonProblem/Diagrams/SpaceAxioms.lean) write the tests and all
  the comparison laws. [GrammarTest](ReasonProblem/Diagrams/GrammarTest.lean),
  [ParticipantTest](ReasonProblem/Diagrams/ParticipantTest.lean),
  [DomainReading](ReasonProblem/Diagrams/DomainReading.lean) and
  [LawReading](ReasonProblem/Diagrams/LawReading.lean) compare the formulas with
  their meanings. See `grammarTest`, `askAt`, `lawsAt` and `completionAt`. The
  interpretation of the classical abbreviations for existence and disjunction
  uses an explicit case parameter.
- [CompareBothWays](ReasonProblem/Diagrams/CompareBothWays.lean) checks
  Agreement and Balance with both orientations.
  [RecordFormula](ReasonProblem/Diagrams/RecordFormula.lean) proves
  `consistentAt`, `forcesAt` and `existingDecision`.
  [RegroupCheck](ReasonProblem/Diagrams/RegroupCheck.lean) verifies
  `paper_identity` and `paper_legal` against the space paper's inductive rules,
  with no conversion via numerical weights.
- [Deductions](ReasonProblem/Diagrams/Deductions.lean) defines `Raw.bare` and
  `Certificate`. [Assume](ReasonProblem/Diagrams/Assume.lean),
  [SlotProofs](ReasonProblem/Diagrams/SlotProofs.lean),
  [FormulaProofs](ReasonProblem/Diagrams/FormulaProofs.lean) and
  [UseRule](ReasonProblem/Diagrams/UseRule.lean) construct proofs in that
  calculus. [RepeatedReference](ReasonProblem/Diagrams/RepeatedReference.lean)
  supplies `no_repeat_proof : Certificate forbidRepeat`, with no case parameter,
  comprehension or induction rule in the smaller book.

## A Finite Proof of Infinity

[Paper](../a_finite_proof_of_infinity.md)

All modules below are in `ReasonProblem.Diagrams.Reflection`.

- [InfiniteQuestions](ReasonProblem/Diagrams/InfiniteQuestions.lean),
  [QuestionBound](ReasonProblem/Diagrams/QuestionBound.lean) and
  [QuestionReplies](ReasonProblem/Diagrams/QuestionReplies.lean) prove
  `Space.threshold`, `Space.anyRecord`, `Space.fixedAnswers` and
  `Space.notAllPatterns` about the stock grammar and lawful replies.
- In `FiniteProof`, [LastRule](ReasonProblem/Diagrams/LastRule.lean),
  [ProofSyntax](ReasonProblem/Diagrams/ProofSyntax.lean) and
  [ProofMeaning](ReasonProblem/Diagrams/ProofMeaning.lean) define the grammar
  test, first-order formulas and their meaning.
  [ObjectProof](ReasonProblem/Diagrams/ObjectProof.lean) gives the complete list
  of proof constructors. [ObjectSound](ReasonProblem/Diagrams/ObjectSound.lean)
  proves soundness for arbitrary grammars.
- [Predecessors](ReasonProblem/Diagrams/Predecessors.lean),
  [OrdinalNames](ReasonProblem/Diagrams/OrdinalNames.lean),
  [SetSentences](ReasonProblem/Diagrams/SetSentences.lean) and
  [Schemes](ReasonProblem/Diagrams/Schemes.lean) give the two rules,
  interpretation, target sentences and schemes with parameters.
- [DeepInfinity](ReasonProblem/Diagrams/DeepInfinity.lean),
  [DeepFoundation](ReasonProblem/Diagrams/DeepFoundation.lean),
  [DeepChoice](ReasonProblem/Diagrams/DeepChoice.lean),
  [NoSingleton](ReasonProblem/Diagrams/NoSingleton.lean) and
  [ConstantImage](ReasonProblem/Diagrams/ConstantImage.lean) supply proofs with
  the structural induction rule disabled. Choice holds here because every family
  of nonempty sets is empty.
- [PredecessorInduction](ReasonProblem/Diagrams/PredecessorInduction.lean),
  [NumberCases](ReasonProblem/Diagrams/NumberCases.lean),
  [DeepNoPower](ReasonProblem/Diagrams/DeepNoPower.lean),
  [SameMembers](ReasonProblem/Diagrams/SameMembers.lean),
  [DeepExtensionality](ReasonProblem/Diagrams/DeepExtensionality.lean),
  [UnionReading](ReasonProblem/Diagrams/UnionReading.lean) and
  [DeepUnion](ReasonProblem/Diagrams/DeepUnion.lean) finish the table with
  induction enabled.
- [OrderReading](ReasonProblem/Diagrams/OrderReading.lean) proves `members`,
  `betweenNumbers`, `correspondence` and `correspondenceExact`.
  [OrdinalInterpretation](ReasonProblem/Diagrams/OrdinalInterpretation.lean)
  checks the translation for every set formula. See `fragment` for six
  certificates and `limits` for four exclusions in this one interpretation.

## A Model for the Proof Rules

[Paper](../a_model_for_the_proof_rules.md)

All declarations are in `ReasonProblem.Diagrams.Reflection.Henkin`. Classical
cases are an explicit hypothesis of the model construction. The following
argument never uses Lean's axiom of choice.

- [ClassicalSteps](ReasonProblem/Diagrams/ClassicalSteps.lean),
  [InstanceFormula](ReasonProblem/Diagrams/InstanceFormula.lean),
  [FreshLetters](ReasonProblem/Diagrams/FreshLetters.lean),
  [FormulaNumbers](ReasonProblem/Diagrams/FormulaNumbers.lean),
  [LayoutProof](ReasonProblem/Diagrams/LayoutProof.lean),
  [WitnessSlot](ReasonProblem/Diagrams/WitnessSlot.lean) construct proofs on
  every layout and introduce a fresh letter. See `possibleStart`, `generalizeN`
  and `generalizeP`.
- [DecideLine](ReasonProblem/Diagrams/DecideLine.lean),
  [DecisionsTogether](ReasonProblem/Diagrams/DecisionsTogether.lean),
  [TruthClauses](ReasonProblem/Diagrams/TruthClauses.lean),
  [TermModel](ReasonProblem/Diagrams/TermModel.lean),
  [TermEquality](ReasonProblem/Diagrams/TermEquality.lean),
  [TheoryPrinciples](ReasonProblem/Diagrams/TheoryPrinciples.lean),
  [FalseAnswer](ReasonProblem/Diagrams/FalseAnswer.lean) give the decisions,
  witnesses, truth lemma, equality and two principles. See `truth`, `sound`,
  `comprehension` and `modelMark`.
- [Scopes](ReasonProblem/Diagrams/Scopes.lean),
  [DefinableRows](ReasonProblem/Diagrams/DefinableRows.lean),
  [LetterTests](ReasonProblem/Diagrams/LetterTests.lean),
  [InternalAlphabet](ReasonProblem/Diagrams/InternalAlphabet.lean) require
  actual formulas for comprehension and for the five tests on names.
- [LocalReadings](ReasonProblem/Diagrams/LocalReadings.lean),
  [VisibleTables](ReasonProblem/Diagrams/VisibleTables.lean),
  [TableComparison](ReasonProblem/Diagrams/TableComparison.lean),
  [WriteTables](ReasonProblem/Diagrams/WriteTables.lean),
  [JoinReadings](ReasonProblem/Diagrams/JoinReadings.lean),
  [EveryInput](ReasonProblem/Diagrams/EveryInput.lean),
  [Pullback](ReasonProblem/Diagrams/Pullback.lean) verify the local tables,
  induction on definable conditions and `Atlas.obstruction`.
- [NoCertificate](ReasonProblem/Diagrams/NoCertificate.lean) gives the
  unprovability test `noCertificate` for actual proof-book derivations and an
  explicit `notDefinable` example. The construction of an inspection from the
  proposed set axioms is a separate step.

## Recursion in a Proposed Interpretation

[Paper](../recursion_in_a_proposed_interpretation.md)

These are **conditional** results about the set axioms under test. No set theory
is assumed in the proof about the space axioms.

- [RepresentedObjects](ReasonProblem/Diagrams/RepresentedObjects.lean),
  [SetContext](ReasonProblem/Diagrams/SetContext.lean),
  [SetDefinitions](ReasonProblem/Diagrams/SetDefinitions.lean),
  [Fragment](ReasonProblem/Diagrams/Fragment.lean),
  [BasicSetTerms](ReasonProblem/Diagrams/BasicSetTerms.lean) implement values
  with existing names, formulas for definitions and the hypotheses on a proposed
  interpretation. `Fragment.separate` takes the syntax of a set formula and an
  assignment.
- [SuccessorCarrier](ReasonProblem/Diagrams/SuccessorCarrier.lean),
  [BranchTags](ReasonProblem/Diagrams/BranchTags.lean),
  [BranchRecovery](ReasonProblem/Diagrams/BranchRecovery.lean),
  [InternalSigns](ReasonProblem/Diagrams/InternalSigns.lean) prove Theorem 1
  including the recovery of both entries and induction limited to definable
  conditions.
- [OrderedTerms](ReasonProblem/Diagrams/OrderedTerms.lean),
  [SetGraphs](ReasonProblem/Diagrams/SetGraphs.lean) construct ordered pairs,
  products and definable tables within the interpretation.
- [LocalRows](ReasonProblem/Diagrams/LocalRows.lean),
  [CompatibleRows](ReasonProblem/Diagrams/CompatibleRows.lean),
  [CombinedRows](ReasonProblem/Diagrams/CombinedRows.lean),
  [RowRecursion](ReasonProblem/Diagrams/RowRecursion.lean) prove Theorem 2.
  `Operation.equation` gives the equations of the whole table and
  `Operation.unique` gives uniqueness up to the proposed equality.

## Inspecting the Proof Rules from Within

[Paper](../inspecting_the_proof_rules_from_within.md)

Theorem 2 is conditional on the set axioms under test. Theorem 1 is a
contradiction in the term model of the specified proof calculus, with classical
cases displayed as a metatheoretic hypothesis.

- [InternalFunctions](ReasonProblem/Diagrams/InternalFunctions.lean),
  [BindingSlots](ReasonProblem/Diagrams/BindingSlots.lean),
  [PairedColumns](ReasonProblem/Diagrams/PairedColumns.lean),
  [BoundAlphabet](ReasonProblem/Diagrams/BoundAlphabet.lean),
  [CodeBranches](ReasonProblem/Diagrams/CodeBranches.lean) give function spaces,
  slot changes and interpretation of the constructors.
- [EvaluatingTerms](ReasonProblem/Diagrams/EvaluatingTerms.lean),
  [TermEquations](ReasonProblem/Diagrams/TermEquations.lean),
  [TermOutputs](ReasonProblem/Diagrams/TermOutputs.lean),
  [TruthTable](ReasonProblem/Diagrams/TruthTable.lean),
  [TruthEquations](ReasonProblem/Diagrams/TruthEquations.lean),
  [MovingSlots](ReasonProblem/Diagrams/MovingSlots.lean),
  [MoveEquations](ReasonProblem/Diagrams/MoveEquations.lean) construct the four
  evaluation and substitution tables.
- [MarkTests](ReasonProblem/Diagrams/MarkTests.lean),
  [ReadingMarks](ReasonProblem/Diagrams/ReadingMarks.lean),
  [MarkEquations](ReasonProblem/Diagrams/MarkEquations.lean),
  [ReadingRules](ReasonProblem/Diagrams/ReadingRules.lean) define one set of
  marks by Separation.
- [InternalLookups](ReasonProblem/Diagrams/InternalLookups.lean),
  [InternalRewriting](ReasonProblem/Diagrams/InternalRewriting.lean),
  [InspectionLogic](ReasonProblem/Diagrams/InspectionLogic.lean),
  [InspectionBinders](ReasonProblem/Diagrams/InspectionBinders.lean),
  [InspectionEquality](ReasonProblem/Diagrams/InspectionEquality.lean),
  [InspectionInduction](ReasonProblem/Diagrams/InspectionInduction.lean),
  [InspectionClosure](ReasonProblem/Diagrams/InspectionClosure.lean) check every
  inference. See `instanceRow` for the subset used at comprehension and
  `inspectionClosed` for Lemma 3.
- [ReadingExpressions](ReasonProblem/Diagrams/ReadingExpressions.lean),
  [ReadingQuestion](ReasonProblem/Diagrams/ReadingQuestion.lean),
  [InternalOmission](ReasonProblem/Diagrams/InternalOmission.lean) evaluate the
  single question and prove Theorem 2 as `internalOmission`.
- [SetPresentation](ReasonProblem/Diagrams/SetPresentation.lean),
  [PresentingFormulas](ReasonProblem/Diagrams/PresentingFormulas.lean),
  [SignsByLetter](ReasonProblem/Diagrams/SignsByLetter.lean),
  [PartialNames](ReasonProblem/Diagrams/PartialNames.lean) give the formulas for
  the five tests on names, including a restricted domain.
- [SetCandidates](ReasonProblem/Diagrams/SetCandidates.lean),
  [FreePositions](ReasonProblem/Diagrams/FreePositions.lean),
  [ChangingParameters](ReasonProblem/Diagrams/ChangingParameters.lean),
  [TestedAxioms](ReasonProblem/Diagrams/TestedAxioms.lean),
  [CandidateNames](ReasonProblem/Diagrams/CandidateNames.lean) transfer the pure
  sentences, limit each scheme instance to a finite stack of parameters and
  prove Theorem 1 as `Candidate.Names.excluded`.

## Translating the Set Axioms

[Paper](../translating_set_axioms.md)

- [VariableChanges](ReasonProblem/Diagrams/VariableChanges.lean),
  [BindingBlocks](ReasonProblem/Diagrams/BindingBlocks.lean),
  [TupleSlots](ReasonProblem/Diagrams/TupleSlots.lean) expand finite blocks of
  both kinds of quantifier.
- [InterpretationTests](ReasonProblem/Diagrams/InterpretationTests.lean),
  [TranslatingSets](ReasonProblem/Diagrams/TranslatingSets.lean) give the three
  formulas of an interpretation, the recursive translation and Lemma 2,
  `Interpretation.translated`.
- [TupleContexts](ReasonProblem/Diagrams/TupleContexts.lean),
  [TupleWitnesses](ReasonProblem/Diagrams/TupleWitnesses.lean) quantify over
  tuples in arbitrary larger scopes.
- [TaggingTuples](ReasonProblem/Diagrams/TaggingTuples.lean),
  [OneTupleName](ReasonProblem/Diagrams/OneTupleName.lean),
  [TupleRecognition](ReasonProblem/Diagrams/TupleRecognition.lean),
  [TupleIncidence](ReasonProblem/Diagrams/TupleIncidence.lean) supply a
  predicate name for each tuple and formulas for the tests in §3.
  `Interpretation.names` supplies the required representation without making a
  simultaneous choice of names.
- [SubstitutionSentence](ReasonProblem/Diagrams/SubstitutionSentence.lean),
  [CommonParameters](ReasonProblem/Diagrams/CommonParameters.lean) state the
  requirements as finite proofs of explicit formulas. `Interpretation.noFixed`
  and `Interpretation.noCommon` prove Theorem 1 for the fragment. `noFixedZFC`
  and `noCommonZFC` specialize it to ZFC.

These are theorems about the proof rules with `Space.ClassicalCases` explicit.
They include arbitrary finite numbers of writing and predicate slots. The shared
parameter condition has a proof of existence.

## A Finite Obstruction to Interpreting ZFC

[Paper](../a_finite_obstruction_to_interpreting_zfc.md)

The theorems are in `ReasonProblem.Diagrams.Reflection.Approximation`.

- [MembershipLetters](ReasonProblem/Diagrams/MembershipLetters.lean),
  [WitnessLetter](ReasonProblem/Diagrams/WitnessLetter.lean) give an address for
  each set formula with letters, and supply fresh letters without changing the
  earlier decisions.
- [FiniteLists](ReasonProblem/Diagrams/FiniteLists.lean),
  [ExtendingLists](ReasonProblem/Diagrams/ExtendingLists.lean),
  [FiniteDecisions](ReasonProblem/Diagrams/FiniteDecisions.lean),
  [LimitClauses](ReasonProblem/Diagrams/LimitClauses.lean),
  [LimitModel](ReasonProblem/Diagrams/LimitModel.lean) give the compactness
  argument. Lemma 3 is `compact`. It transfers every single truth in the limit
  back to some presentation with the given finite requirements.
- [BracketReadings](ReasonProblem/Diagrams/BracketReadings.lean),
  [VisibleReadings](ReasonProblem/Diagrams/VisibleReadings.lean) give the graph
  formula in the limit and show that a presentation in the term model cannot
  have a definable bracket with the required omission.
- [ReadingSlots](ReasonProblem/Diagrams/ReadingSlots.lean),
  [ReadingCondition](ReasonProblem/Diagrams/ReadingCondition.lean),
  [ReadingExpressionsAtSlots](ReasonProblem/Diagrams/ReadingExpressionsAtSlots.lean),
  [ReadingTheBook](ReasonProblem/Diagrams/ReadingTheBook.lean),
  [FiniteOmission](ReasonProblem/Diagrams/FiniteOmission.lean) build one
  membership formula for a reading of a book of rules. See `reportAt`, `noLimit`
  and `finite`.
- [FiniteInterpretations](ReasonProblem/Diagrams/FiniteInterpretations.lean),
  [SeparateProofs](ReasonProblem/Diagrams/SeparateProofs.lean) give Lemma 2 and
  Theorem 1. `finiteObstruction` and `finiteZFC` exclude joint proofs even if
  the interpretation can change with the finite conjunction. `oneList` handles
  all three proof formats with the same list.

These statements use the explicit metatheoretic hypothesis
`Space.ClassicalCases`. `Part` is a finite tree of conjunctions with axioms at
the leaves. The proof establishes existence of an obstructing tree without
extracting its individual leaves.

## The Observer and the Empty Set

[Paper](../the_observer_and_the_empty_set.md)

- [OtherThanTheObserver](ReasonProblem/Diagrams/OtherThanTheObserver.lean),
  [AnonymousIndividuals](ReasonProblem/Diagrams/AnonymousIndividuals.lean),
  [DifferenceFormulas](ReasonProblem/Diagrams/DifferenceFormulas.lean),
  [MissingMembership](ReasonProblem/Diagrams/MissingMembership.lean) test
  membership defined by Difference with the Observer as a parameter.
  `firstStage` gives the positive example. `differentIsNotMembership` uses the
  transposition of two anonymous individuals. `insufficient` applies it to
  Extensionality, Pairing and Foundation.
- [MembershipByFormation](ReasonProblem/Diagrams/MembershipByFormation.lean)
  checks all four legal Collections in `legal`. The regrouping in `regroups`
  gives `mutualMembers`. The theorem `directImpossible` also allows different
  interpretations of equality.
- [MembershipDeductions](ReasonProblem/Diagrams/MembershipDeductions.lean),
  [TheFirstSingleton](ReasonProblem/Diagrams/TheFirstSingleton.lean) give rules
  with a premise, prove `Deduction.sound` and build the proof trees
  `allSingles`, `fromInfinity`, `fromPower` and `different`. They use the same
  syntax for the target as the translation theorems.
- [TheFirstPowerSet](ReasonProblem/Diagrams/TheFirstPowerSet.lean),
  [SuccessorOrder](ReasonProblem/Diagrams/SuccessorOrder.lean),
  [OrdinalSubsets](ReasonProblem/Diagrams/OrdinalSubsets.lean),
  [LocalPowerSets](ReasonProblem/Diagrams/LocalPowerSets.lean) return to the
  finite proofs with the two rules for predecessor marks. `powerAtZero` and
  `proves_singletonScope` use no induction rule. `raiseBoth` and `internalPower`
  give the step used in `proves_powerScope`. None of the proofs in this section
  needs a choice or classical cases hypothesis.

## Does Change Help Us Derive Set Theory?

[Paper](../change_and_the_proof_rules.md)

- [ChangingAnswers](ReasonProblem/Diagrams/ChangingAnswers.lean),
  [TwoPositions](ReasonProblem/Diagrams/TwoPositions.lean) give the tests for
  keeping other relationships fixed and responding to a trigger.
  `preservedAfter` locates the system that must be extended. `schedules` and
  `missingSchedule` require two given positions.
- [WrittenChanges](ReasonProblem/Diagrams/WrittenChanges.lean),
  [RecordingChanges](ReasonProblem/Diagrams/RecordingChanges.lean),
  [ExtendingRecords](ReasonProblem/Diagrams/ExtendingRecords.lean),
  [AllResponses](ReasonProblem/Diagrams/AllResponses.lean) interpret rules in
  the model of the proof calculus. `Policy.covers` gives a record for any input.
  `Policy.history` gives a common table for a determinate rule.
  `Policy.Run.uniqueAt` checks agreement of all such tables on pairs.
- [EvolutionSentence](ReasonProblem/Diagrams/EvolutionSentence.lean),
  [ReadingTransitions](ReasonProblem/Diagrams/ReadingTransitions.lean),
  [ReadingRecords](ReasonProblem/Diagrams/ReadingRecords.lean) write the two
  permissions with the hypotheses and all parameters bound.
  `Specification.holds` verifies each sentence in the model.
- [ProofsWithChanges](ReasonProblem/Diagrams/ProofsWithChanges.lean) allows
  these sentences explicitly in `WithChanges`. The theorem `Change.limit` gives
  one finite obstruction even with this grant. `Change.noZFC` applies it to all
  of ZFC. The argument about proofs takes classical cases explicitly. No
  declaration assumes a physical move, invokes Choice or imports the time
  formalization.

## Comparing Two Patterns with Collections

[Paper](../comparing_two_patterns.md)

[IntervalPatterns](ReasonProblem/Diagrams/IntervalPatterns.lean),
[IntervalQuestions](ReasonProblem/Diagrams/IntervalQuestions.lean) check
formation and Participation.
[IntervalEvidence](ReasonProblem/Diagrams/IntervalEvidence.lean),
[IntervalOrder](ReasonProblem/Diagrams/IntervalOrder.lean),
[ComparingPatterns](ReasonProblem/Diagrams/ComparingPatterns.lean) construct and
check finite deductions from the three starting decisions. `Axis.decide` builds
the tree.

[LinePreferences](ReasonProblem/Diagrams/LinePreferences.lean),
[LineAgreement](ReasonProblem/Diagrams/LineAgreement.lean),
[FiniteTolerance](ReasonProblem/Diagrams/FiniteTolerance.lean),
[LineReadings](ReasonProblem/Diagrams/LineReadings.lean),
[FiniteApproach](ReasonProblem/Diagrams/FiniteApproach.lean),
[LineSeparation](ReasonProblem/Diagrams/LineSeparation.lean),
[LawfulLine](ReasonProblem/Diagrams/LawfulLine.lean) verify the laws on a line
using finite ratios. [PlacingLabels](ReasonProblem/Diagrams/PlacingLabels.lean),
[AvailableStops](ReasonProblem/Diagrams/AvailableStops.lean),
[ThreePointTest](ReasonProblem/Diagrams/ThreePointTest.lean) give placements on
any stock and `Axis.consistent`.

[PathPositions](ReasonProblem/Diagrams/PathPositions.lean),
[ReflectedIntervals](ReasonProblem/Diagrams/ReflectedIntervals.lean),
[SeparateIntervals](ReasonProblem/Diagrams/SeparateIntervals.lean),
[ThreeToFive](ReasonProblem/Diagrams/ThreeToFive.lean) give direct comparisons
for symmetric intervals.
[MiddleQuestions](ReasonProblem/Diagrams/MiddleQuestions.lean),
[ForcedMatches](ReasonProblem/Diagrams/ForcedMatches.lean),
[AllTies](ReasonProblem/Diagrams/AllTies.lean) classify the necessary answers at
a fixed subject. [PathPrefix](ReasonProblem/Diagrams/PathPrefix.lean),
[UnreadIntervals](ReasonProblem/Diagrams/UnreadIntervals.lean) give two entire
intervals of alternatives omitted by any finite record (`Axis.wholeInterval`).
[ComparisonsInWriting](ReasonProblem/Diagrams/ComparisonsInWriting.lean) check
the readings of the closed formulas, with explicit classical cases for this last
step.

## Comparing Families of Rules

[Paper](../comparing_families_of_rules.md)

[WritingPaths](ReasonProblem/Diagrams/WritingPaths.lean),
[ExceptionLists](ReasonProblem/Diagrams/ExceptionLists.lean),
[FiniteExceptions](ReasonProblem/Diagrams/FiniteExceptions.lean) encode
addresses as paths on three individuals and decide equality of finite rules.
[UnaskedReply](ReasonProblem/Diagrams/UnaskedReply.lean),
[AdaptiveReplies](ReasonProblem/Diagrams/AdaptiveReplies.lean),
[ComparingFamilies](ReasonProblem/Diagrams/ComparingFamilies.lean) separate
local tests from comparisons by singleton families, even for adaptive
questioning.

[SublistsOfRules](ReasonProblem/Diagrams/SublistsOfRules.lean),
[PowerByRules](ReasonProblem/Diagrams/PowerByRules.lean),
[WhenPowerFits](ReasonProblem/Diagrams/WhenPowerFits.lean) construct finite
power sets and give the criterion `Power.anyReading` for arbitrary complete
readings. [NamingTheEmptyRule](ReasonProblem/Diagrams/NamingTheEmptyRule.lean),
[TwoDecoders](ReasonProblem/Diagrams/TwoDecoders.lean) prove the criterion for
removing the empty rule, with two examples.

[DiagonalTest](ReasonProblem/Diagrams/DiagonalTest.lean),
[MissingPattern](ReasonProblem/Diagrams/MissingPattern.lean) build and check the
finite diagonal deduction.
[ReadingExceptions](ReasonProblem/Diagrams/ReadingExceptions.lean),
[SingletonTests](ReasonProblem/Diagrams/SingletonTests.lean),
[FamilyOfTests](ReasonProblem/Diagrams/FamilyOfTests.lean),
[WrittenOverlap](ReasonProblem/Diagrams/WrittenOverlap.lean) recover arbitrary
written conditions by overlap tests, including the missed family for each
proposed comparison.

[ExtendComparison](ReasonProblem/Diagrams/ExtendComparison.lean),
[MenusOfTests](ReasonProblem/Diagrams/MenusOfTests.lean),
[SeveralComparisons](ReasonProblem/Diagrams/SeveralComparisons.lean) extend a
given method, handle any finite list of families and defeat any finite list of
methods. [TestedPowers](ReasonProblem/Diagrams/TestedPowers.lean),
[ImagesOfRules](ReasonProblem/Diagrams/ImagesOfRules.lean) check the formulas
for power sets, separation and images at the family level.

## Checking a Set Theory Proof with Collections

[Paper](../checking_a_set_theory_proof.md)

- [ReadingVariables](ReasonProblem/Diagrams/ReadingVariables.lean),
  [ReadingSetFormulas](ReasonProblem/Diagrams/ReadingSetFormulas.lean) give the
  equality test by one permissible question and recover the formulas from their
  writings.
- [ProofInstructions](ReasonProblem/Diagrams/ProofInstructions.lean),
  [ProofSteps](ReasonProblem/Diagrams/ProofSteps.lean),
  [ReadDeduction](ReasonProblem/Diagrams/ReadDeduction.lean) reconstruct the
  deductions.
  [CertificateLetters](ReasonProblem/Diagrams/CertificateLetters.lean),
  [WriteDeduction](ReasonProblem/Diagrams/WriteDeduction.lean),
  [LogicalCertificates](ReasonProblem/Diagrams/LogicalCertificates.lean),
  [QuantifiedCertificates](ReasonProblem/Diagrams/QuantifiedCertificates.lean),
  [EqualityCertificates](ReasonProblem/Diagrams/EqualityCertificates.lean),
  [EveryDeduction](ReasonProblem/Diagrams/EveryDeduction.lean) prove the
  converse for every deduction, even across renamings.
- [ReadingSchemes](ReasonProblem/Diagrams/ReadingSchemes.lean),
  [ReadingAxioms](ReasonProblem/Diagrams/ReadingAxioms.lean),
  [ReadingPremises](ReasonProblem/Diagrams/ReadingPremises.lean),
  [SetProofChecker](ReasonProblem/Diagrams/SetProofChecker.lean) read the two
  schemes, the eight individual axioms and optional classical premises.
  [SetCheckerSoundness](ReasonProblem/Diagrams/SetCheckerSoundness.lean),
  [CheckingBothSides](ReasonProblem/Diagrams/CheckingBothSides.lean) establish
  conditional truth and the criterion for absence of contradictory certificates.
- [OnlyTheEmptySet](ReasonProblem/Diagrams/OnlyTheEmptySet.lean),
  [ThreeCitations](ReasonProblem/Diagrams/ThreeCitations.lean),
  [CitedPremises](ReasonProblem/Diagrams/CitedPremises.lean) prove that every
  successful proof of the first singleton cites Pairing, Power Set or Infinity.
  [SameInstructions](ReasonProblem/Diagrams/SameInstructions.lean),
  [CheckingAndDeriving](ReasonProblem/Diagrams/CheckingAndDeriving.lean) check
  the three certificates and connect proof checking to the finite obstruction in
  the calculus of writings and possible answers.
- [ProblemAudit](ProblemAudit.lean) also runs the checker on proofs, modified
  citations, scheme instances and out-of-scope variables.

## One Interpretation on Finite Writings

[Paper](../one_interpretation_on_finite_writings.md)

- [ReplayingDeductions](ReasonProblem/Diagrams/ReplayingDeductions.lean),
  [OpenCases](ReasonProblem/Diagrams/OpenCases.lean),
  [FreshRenaming](ReasonProblem/Diagrams/FreshRenaming.lean),
  [FiniteRefutations](ReasonProblem/Diagrams/FiniteRefutations.lean),
  [EliminatingNewLetters](ReasonProblem/Diagrams/EliminatingNewLetters.lean)
  handle the initial denial, closing free letters, witnesses and
  counterexamples.
- [RelativeNegation](ReasonProblem/Diagrams/RelativeNegation.lean),
  [TwoExtensions](ReasonProblem/Diagrams/TwoExtensions.lean),
  [AllBrackets](ReasonProblem/Diagrams/AllBrackets.lean),
  [ProcessingAList](ReasonProblem/Diagrams/ProcessingAList.lean),
  [FiniteContinuations](ReasonProblem/Diagrams/FiniteContinuations.lean) prove
  that every request is reached under relative double negation, using finite
  lists of brackets and no numerical enumeration.
- [ConsequencesAtStates](ReasonProblem/Diagrams/ConsequencesAtStates.lean),
  [ClausesOfDecisions](ReasonProblem/Diagrams/ClausesOfDecisions.lean),
  [RelativeTruth](ReasonProblem/Diagrams/RelativeTruth.lean),
  [RelativeSoundness](ReasonProblem/Diagrams/RelativeSoundness.lean),
  [ACommonReading](ReasonProblem/Diagrams/ACommonReading.lean) connect the
  deductions from finite conditions to equality, membership and relative truth.
- [AllTheAxioms](ReasonProblem/Diagrams/AllTheAxioms.lean),
  [FiniteInputs](ReasonProblem/Diagrams/FiniteInputs.lean) prove completeness,
  compactness and the equivalence of consistency with a single common
  interpretation. The double-negation version needs no assumption of classical
  cases.
- [ClosingFreeLetters](ReasonProblem/Diagrams/ClosingFreeLetters.lean),
  [AskingForAProof](ReasonProblem/Diagrams/AskingForAProof.lean),
  [RecognizeOpenFormulas](ReasonProblem/Diagrams/RecognizeOpenFormulas.lean),
  [DecidingEachCondition](ReasonProblem/Diagrams/DecidingEachCondition.lean),
  [OrdinaryOnSigns](ReasonProblem/Diagrams/OrdinaryOnSigns.lean),
  [ProofCasesOnly](ReasonProblem/Diagrams/ProofCasesOnly.lean) restrict the case
  analysis needed to construct the ordinary model to existence of checked
  proofs.
- [NamingTheCommonReading](ReasonProblem/Diagrams/NamingTheCommonReading.lean)
  explains why the resulting external names need not give a membership test
  inside the model of the calculus of writings and possible answers.

## Choosing from Two Sets

[Paper](../choosing_from_two_sets.md)

- [EqualityOfInputs](ReasonProblem/Diagrams/EqualityOfInputs.lean),
  [ChoicesForTwoInputs](ReasonProblem/Diagrams/ChoicesForTwoInputs.lean),
  [ChoosingFromAPair](ReasonProblem/Diagrams/ChoosingFromAPair.lean),
  [TwoInputsAndEquality](ReasonProblem/Diagrams/TwoInputsAndEquality.lean)
  obtain two linked outputs from a graph and, separately, from equality cases.
- [TwoSubsets](ReasonProblem/Diagrams/TwoSubsets.lean),
  [ReadingEachSubset](ReasonProblem/Diagrams/ReadingEachSubset.lean),
  [TheTwoAnswers](ReasonProblem/Diagrams/TheTwoAnswers.lean),
  [DecidingAFormula](ReasonProblem/Diagrams/DecidingAFormula.lean) turn one
  parameterized Separation instance and linked outputs into a case split on any
  formula.
- [OpenConsequences](ReasonProblem/Diagrams/OpenConsequences.lean),
  [CasesWithParameters](ReasonProblem/Diagrams/CasesWithParameters.lean),
  [RemovingClassicalCitations](ReasonProblem/Diagrams/RemovingClassicalCitations.lean)
  handle arbitrary parameters and prove the equivalence of the two ZFC readers.
- [ClassicalInsideTheModel](ReasonProblem/Diagrams/ClassicalInsideTheModel.lean),
  [WritingACaseSplit](ReasonProblem/Diagrams/WritingACaseSplit.lean),
  [CasesInAStructure](ReasonProblem/Diagrams/CasesInAStructure.lean) sharpen the
  consistency criterion, construct a concrete certificate with five citations
  and prove the equivalence for truth in a structure.
  [ProblemAudit](ProblemAudit.lean) runs the certificate for a split on Infinity
  and changes the Choice citation to check rejection.

## Reading Membership from Finite Names

[Paper](../reading_membership_from_finite_names.md)

- [BatchesInside](ReasonProblem/Diagrams/BatchesInside.lean),
  [WhichBatches](ReasonProblem/Diagrams/WhichBatches.lean),
  [OutsiderOrEntry](ReasonProblem/Diagrams/OutsiderOrEntry.lean) compare the
  internally generated batches with the individual literal names.
- [ThreeKindsOfEntries](ReasonProblem/Diagrams/ThreeKindsOfEntries.lean),
  [TheBracketTable](ReasonProblem/Diagrams/TheBracketTable.lean),
  [AProposedReader](ReasonProblem/Diagrams/AProposedReader.lean),
  [ReadingOneRecord](ReasonProblem/Diagrams/ReadingOneRecord.lean) recover a
  bracket from membership questions using two markers.
- [SearchWithinABatch](ReasonProblem/Diagrams/SearchWithinABatch.lean),
  [EnoughNames](ReasonProblem/Diagrams/EnoughNames.lean),
  [ClosedNameTables](ReasonProblem/Diagrams/ClosedNameTables.lean),
  [LastNameStep](ReasonProblem/Diagrams/LastNameStep.lean),
  [WhatANameDenotes](ReasonProblem/Diagrams/WhatANameDenotes.lean) establish
  existence and correctness of the name search on literals without assuming
  standardness of all internal signs.
- [AQuestionForTheReader](ReasonProblem/Diagrams/AQuestionForTheReader.lean),
  [NoMembershipReader](ReasonProblem/Diagrams/NoMembershipReader.lean),
  [FormulasOnSigns](ReasonProblem/Diagrams/FormulasOnSigns.lean) construct the
  diagonal set and exclude every internal membership formula, with parameters
  allowed.
- [OtherSpellings](ReasonProblem/Diagrams/OtherSpellings.lean),
  [SpellingTables](ReasonProblem/Diagrams/SpellingTables.lean),
  [ReadingOtherCodes](ReasonProblem/Diagrams/ReadingOtherCodes.lean),
  [AnInternalCombiningRule](ReasonProblem/Diagrams/AnInternalCombiningRule.lean),
  [TheCommonModelCannotRead](ReasonProblem/Diagrams/TheCommonModelCannotRead.lean)
  exclude alternate codes with expressible assembly and apply the result to the
  common interpretation on writings.

## What Finite Collections Can Generate

[Paper](../what_finite_collections_can_generate.md)

The namespace is `Diagrams.Reflection.Target.Generation`.

- [AddressesForLeaves](ReasonProblem/Diagrams/AddressesForLeaves.lean),
  [RecoveringSubtrees](ReasonProblem/Diagrams/RecoveringSubtrees.lean) encode
  trees of arbitrary depth by sets of paths with labels. `branchInj` recovers
  both inputs.
- [RulesForGeneration](ReasonProblem/Diagrams/RulesForGeneration.lean),
  [AFormulaForResults](ReasonProblem/Diagrams/AFormulaForResults.lean),
  [CombiningCertificates](ReasonProblem/Diagrams/CombiningCertificates.lean),
  [ReadingGeneratedObjects](ReasonProblem/Diagrams/ReadingGeneratedObjects.lean)
  express rule applications and tables in the language of sets.
  `System.Forced.reads` proves existence and uniqueness at every actual
  construction, even when a rule is partial or ambiguous on other inputs.
- [ASetBeyondTheRules](ReasonProblem/Diagrams/ASetBeyondTheRules.lean),
  [MoreStartingObjects](ReasonProblem/Diagrams/MoreStartingObjects.lean) give
  the missing set. `System.Forced.differs` exhibits a particular code
  distinguishing it from a construction. `System.beyond` allows any set of
  additional starting objects.
- [AnArbitraryStockOfPoints](ReasonProblem/Diagrams/AnArbitraryStockOfPoints.lean),
  [SpecifyingTheGroupingRule](ReasonProblem/Diagrams/SpecifyingTheGroupingRule.lean),
  [ALegalGroupingInterpretation](ReasonProblem/Diagrams/ALegalGroupingInterpretation.lean)
  apply this to the `Space.Built` grammar. `candidateOmission` takes a proposed
  structure with its own equality and a formula with parameters.
- [AlternativeGroupingRules](ReasonProblem/Diagrams/AlternativeGroupingRules.lean),
  [DecidingWhichRuleToUse](ReasonProblem/Diagrams/DecidingWhichRuleToUse.lean)
  let any finite list of rules supply the results, with no restriction on how a
  rule is selected. `Menu.omitted` is Theorem 1.

## A System of Answers for Every Pattern

[Paper](../a_system_of_answers_for_every_pattern.md)

The namespace is `Diagrams.Reflection.Interval.Possibility`.

- [OneMovingPosition](ReasonProblem/Diagrams/OneMovingPosition.lean),
  [AveragingPositions](ReasonProblem/Diagrams/AveragingPositions.lean),
  [SpansOfAssignments](ReasonProblem/Diagrams/SpansOfAssignments.lean),
  [SettlingAnOrder](ReasonProblem/Diagrams/SettlingAnOrder.lean) prove that one
  outside quarter settles a pair of descriptions.
- [TwoQuestionsPerStage](ReasonProblem/Diagrams/TwoQuestionsPerStage.lean),
  [FixedEndpoints](ReasonProblem/Diagrams/FixedEndpoints.lean),
  [RetainingAnInterval](ReasonProblem/Diagrams/RetainingAnInterval.lean),
  [ReadingTheSelectedSide](ReasonProblem/Diagrams/ReadingTheSelectedSide.lean)
  prove permission and strictness for both questions at every step.
- [ChoosingTheQuarter](ReasonProblem/Diagrams/ChoosingTheQuarter.lean),
  [OneIntervalAtEachRequest](ReasonProblem/Diagrams/OneIntervalAtEachRequest.lean),
  [AnswersThatPersist](ReasonProblem/Diagrams/AnswersThatPersist.lean),
  [DecisionsOnEveryTriple](ReasonProblem/Diagrams/DecisionsOnEveryTriple.lean),
  [AllTheAnswersTogether](ReasonProblem/Diagrams/AllTheAnswersTogether.lean)
  assign every position a unique interval. Every preference eventually agrees
  with a finite calculation.
- [LawsOnFiniteQuestions](ReasonProblem/Diagrams/LawsOnFiniteQuestions.lean),
  [OneMarginForTheInterval](ReasonProblem/Diagrams/OneMarginForTheInterval.lean),
  [ACommonPerturbation](ReasonProblem/Diagrams/ACommonPerturbation.lean),
  [DistinguishingAllIndividuals](ReasonProblem/Diagrams/DistinguishingAllIndividuals.lean)
  verify all eight laws in `allLaws`. A common tolerance provides uniform
  witnesses for Stability and distinction of individuals.
- [AReaderOfComparisons](ReasonProblem/Diagrams/AReaderOfComparisons.lean),
  [RetrievingAnyBit](ReasonProblem/Diagrams/RetrievingAnyBit.lean),
  [ExactlyTheReadablePatterns](ReasonProblem/Diagrams/ExactlyTheReadablePatterns.lean)
  give the first reader, its precise depth and `patterns`, the equivalence of
  readability and individual case splits.
- [OnlyAFiniteBeginning](ReasonProblem/Diagrams/OnlyAFiniteBeginning.lean),
  [RealizingOneRecord](ReasonProblem/Diagrams/RealizingOneRecord.lean),
  [AnyRemainingPattern](ReasonProblem/Diagrams/AnyRemainingPattern.lean) give a
  finite placement and allow arbitrary changes to the tail. The last group below
  computes a bound from the requested comparisons alone.
- [StructuresOnWritings](ReasonProblem/Diagrams/StructuresOnWritings.lean),
  [AllFormulasOnOneSystem](ReasonProblem/Diagrams/AllFormulasOnOneSystem.lean),
  [AConditionalSystemForZFC](ReasonProblem/Diagrams/AConditionalSystemForZFC.lean),
  [QuestionsAboutProofExistence](ReasonProblem/Diagrams/QuestionsAboutProofExistence.lean),
  [TruthAndProofAreTwoQuestions](ReasonProblem/Diagrams/TruthAndProofAreTwoQuestions.lean)
  apply this construction to formula truth and proof existence.
  `sameRequirement`, `fixed`, `exactCondition` and `exactBoth` distinguish the
  conditional representation from an unconditional derivation.
- [AListOfComparisonResults](ReasonProblem/Diagrams/AListOfComparisonResults.lean),
  [FollowingOneBranch](ReasonProblem/Diagrams/FollowingOneBranch.lean),
  [WhichQuestionComesNext](ReasonProblem/Diagrams/WhichQuestionComesNext.lean),
  [AskingForTheSecondBit](ReasonProblem/Diagrams/AskingForTheSecondBit.lean)
  implement the first reader by following just the supplied branch and check the
  first three queries of an example by computation.
- [WritingAtAnAddress](ReasonProblem/Diagrams/WritingAtAnAddress.lean),
  [ComputingTheSecondaryReply](ReasonProblem/Diagrams/ComputingTheSecondaryReply.lean),
  [OneComparisonPerBit](ReasonProblem/Diagrams/OneComparisonPerBit.lean),
  [CalculatingTheNextQuestion](ReasonProblem/Diagrams/CalculatingTheNextQuestion.lean)
  implement the shorter reader. `Calculated.legal` and `Calculated.retrieves`
  prove its question count and correctness.
- [WhenAnOrderIsSettled](ReasonProblem/Diagrams/WhenAnOrderIsSettled.lean),
  [ADeadlineForEachQuestion](ReasonProblem/Diagrams/ADeadlineForEachQuestion.lean),
  [ARecordOfPatternBits](ReasonProblem/Diagrams/ARecordOfPatternBits.lean),
  [APlacementFromFiniteBits](ReasonProblem/Diagrams/APlacementFromFiniteBits.lean),
  [ACommonBoundForARecord](ReasonProblem/Diagrams/ACommonBoundForARecord.lean)
  compute a finite bound for a whole record and a placement from the first bits.
  See `Calculated.sameRecord` and `Calculated.finiteVersion`.

## Foundation and a Finite Record

[Paper](../foundation_and_a_finite_record.md)

- [ReadingReplacement](ReasonProblem/Diagrams/ReadingReplacement.lean),
  [ReplacementWithParameters](ReasonProblem/Diagrams/ReplacementWithParameters.lean),
  [SwitchingMemberLists](ReasonProblem/Diagrams/SwitchingMemberLists.lean),
  [TheImageUnderAnExchange](ReasonProblem/Diagrams/TheImageUnderAnExchange.lean),
  [PairsAfterAnExchange](ReasonProblem/Diagrams/PairsAfterAnExchange.lean),
  [BothSchemesAfterAnExchange](ReasonProblem/Diagrams/BothSchemesAfterAnExchange.lean)
  check both schemes on the literal syntax, exchange member lists and recover
  the two coordinates of the new ordered pair.
- [TheNewGraphLanguage](ReasonProblem/Diagrams/TheNewGraphLanguage.lean),
  [ExchangingAGraph](ReasonProblem/Diagrams/ExchangingAGraph.lean),
  [ChoiceAfterAnExchange](ReasonProblem/Diagrams/ChoiceAfterAnExchange.lean),
  [AllButFoundation](ReasonProblem/Diagrams/AllButFoundation.lean) rebuild the
  Choice graph using the starting model's Choice sentence and prove
  `Exchange.keeps` for `Rest`, which lists the other target axioms.
- [TwoOldObjects](ReasonProblem/Diagrams/TwoOldObjects.lean),
  [AnExpressibleTransposition](ReasonProblem/Diagrams/AnExpressibleTransposition.lean),
  [OneSetIsItsOwnSingleton](ReasonProblem/Diagrams/OneSetIsItsOwnSingleton.lean),
  [ReturningToTheSameNames](ReasonProblem/Diagrams/ReturningToTheSameNames.lean),
  [PreservingAGivenSetOfNames](ReasonProblem/Diagrams/PreservingAGivenSetOfNames.lean)
  implement the swap and prove `Target.Rearrangement.preserve` for a model with
  arbitrary names and any old set of objects to protect.
- [PreservingAnInitialSegment](ReasonProblem/Diagrams/PreservingAnInitialSegment.lean),
  [KeepingTheAtomicAnswers](ReasonProblem/Diagrams/KeepingTheAtomicAnswers.lean),
  [AFiniteRecordWithoutFoundation](ReasonProblem/Diagrams/AFiniteRecordWithoutFoundation.lean),
  [CertificatesForFoundation](ReasonProblem/Diagrams/CertificatesForFoundation.lean)
  prove `Interval.Possibility.Modification.change`, `afterAnyRecord`, `noTest`
  and `foundationReport`. The theorem `conditional` takes consistency and the
  proof case splits as explicit hypotheses.

## Positive Evidence for Membership

[Paper](../positive_evidence_for_membership.md)

- [MonotoneGraphRules](ReasonProblem/Diagrams/MonotoneGraphRules.lean),
  [UnfoldingAClosedRule](ReasonProblem/Diagrams/UnfoldingAClosedRule.lean),
  [ACertificateOnTwoNames](ReasonProblem/Diagrams/ACertificateOnTwoNames.lean),
  [PositiveColumnTests](ReasonProblem/Diagrams/PositiveColumnTests.lean),
  [FindingARecordWithCertificates](ReasonProblem/Diagrams/FindingARecordWithCertificates.lean)
  define positive evidence and build the least graph of a monotone rule. Two
  fixed sets turn negative tests into positive ones.
- [RecognizingCertifiedEntries](ReasonProblem/Diagrams/RecognizingCertifiedEntries.lean),
  [EnoughForOneCertifiedStep](ReasonProblem/Diagrams/EnoughForOneCertifiedStep.lean),
  [ACertifiedSearchTree](ReasonProblem/Diagrams/ACertifiedSearchTree.lean),
  [ObtainingTheNameOfANode](ReasonProblem/Diagrams/ObtainingTheNameOfANode.lean),
  [TwoCompetingCertificates](ReasonProblem/Diagrams/TwoCompetingCertificates.lean),
  [ACompetitionOnEveryPair](ReasonProblem/Diagrams/ACompetitionOnEveryPair.lean),
  [TheFirstSetAndItsComplement](ReasonProblem/Diagrams/TheFirstSetAndItsComplement.lean)
  prove `Target.Evidence.Search.noCertificates`. A nonstandard internal witness
  cannot change the conclusion.
- [ThreeIndependentSpellings](ReasonProblem/Diagrams/ThreeIndependentSpellings.lean),
  [WitnessesForAnAtomicClaim](ReasonProblem/Diagrams/WitnessesForAnAtomicClaim.lean)
  give `noVerification` and `noCandidate` for three independent coding
  conventions and an arbitrary presentation of the fragment.
- [AProgramOnWritings](ReasonProblem/Diagrams/AProgramOnWritings.lean),
  [ActionsRepresentedOnLiterals](ReasonProblem/Diagrams/ActionsRepresentedOnLiterals.lean),
  [TakingEitherPart](ReasonProblem/Diagrams/TakingEitherPart.lean),
  [EachProgramStep](ReasonProblem/Diagrams/EachProgramStep.lean),
  [TheTraceFormula](ReasonProblem/Diagrams/TheTraceFormula.lean),
  [CheckingAnActualRun](ReasonProblem/Diagrams/CheckingAnActualRun.lean),
  [NoPositiveProgram](ReasonProblem/Diagrams/NoPositiveProgram.lean) prove
  `Target.Evidence.Machine.relative` for programs with access to a pattern
  defined in the proposed model.
- [AHeadAndTwoTapeHalves](ReasonProblem/Diagrams/AHeadAndTwoTapeHalves.lean),
  [EncodingTapeInputs](ReasonProblem/Diagrams/EncodingTapeInputs.lean),
  [SimulatingEachTapeMove](ReasonProblem/Diagrams/SimulatingEachTapeMove.lean),
  [WritingTheInputTape](ReasonProblem/Diagrams/WritingTheInputTape.lean),
  [FinishingThePreparation](ReasonProblem/Diagrams/FinishingThePreparation.lean),
  [TransferringAnAcceptingRun](ReasonProblem/Diagrams/TransferringAnAcceptingRun.lean),
  [NoMachineForTheMembershipClaims](ReasonProblem/Diagrams/NoMachineForTheMembershipClaims.lean)
  prove `Tape.simulation` and `Tape.noDevice`. The audit runs the compiler on a
  tape with left, right and stationary moves.
- [ThePatternOutsideTheModel](ReasonProblem/Diagrams/ThePatternOutsideTheModel.lean)
  gives `Interval.Possibility.External.noRecognizer` and `outside` for systems
  decoding ZFC.

## Answers That Eventually Settle

[Paper](../answers_that_eventually_settle.md)

The tests on finite files are in `Reflection.SetProof.Completion.Revision`. The
geometry is in `Reflection.Interval.Possibility.Approximate`.

1. [TheNamesInACondition](ReasonProblem/Diagrams/TheNamesInACondition.lean),
   [AnExecutableClosingOperation](ReasonProblem/Diagrams/AnExecutableClosingOperation.lean),
   [TestingTheClosedCondition](ReasonProblem/Diagrams/TestingTheClosedCondition.lean),
   [LookingInAFiniteFile](ReasonProblem/Diagrams/LookingInAFiniteFile.lean)
   close a condition and reduce its refutation to a question for the proof
   checker.
2. [PlansForProofQuestions](ReasonProblem/Diagrams/PlansForProofQuestions.lean),
   [AFileThatSuffices](ReasonProblem/Diagrams/AFileThatSuffices.lean),
   [WhatCanChangeAnAnswer](ReasonProblem/Diagrams/WhatCanChangeAnAnswer.lean),
   [AFiniteSupplyOfRevisions](ReasonProblem/Diagrams/AFiniteSupplyOfRevisions.lean)
   define the finite trees. `Plan.revisionBound` assigns different newly proved
   questions to the changes on nested files.
3. [ChoosingWithProofQuestions](ReasonProblem/Diagrams/ChoosingWithProofQuestions.lean),
   [APlanForOneBatch](ReasonProblem/Diagrams/APlanForOneBatch.lean),
   [ReachingTheRequestedAddress](ReasonProblem/Diagrams/ReachingTheRequestedAddress.lean),
   [SettledAnswersAndAcceptance](ReasonProblem/Diagrams/SettledAnswersAndAcceptance.lean),
   [ReadingTheLimitingRelation](ReasonProblem/Diagrams/ReadingTheLimitingRelation.lean),
   [OneAnswerForEveryFormula](ReasonProblem/Diagrams/OneAnswerForEveryFormula.lean)
   implement the witness construction. `exactRelative` proves the
   double-negation equivalence without a case hypothesis.
4. [AProposedFurtherSearch](ReasonProblem/Diagrams/AProposedFurtherSearch.lean),
   [AnsweringTheChallenge](ReasonProblem/Diagrams/AnsweringTheChallenge.lean),
   [SimultaneousAnswers](ReasonProblem/Diagrams/SimultaneousAnswers.lean),
   [APlanAtEveryAddress](ReasonProblem/Diagrams/APlanAtEveryAddress.lean),
   [IfTheCheckerAcceptsAContradiction](ReasonProblem/Diagrams/IfTheCheckerAcceptsAContradiction.lean),
   [AQuestionAboutOneName](ReasonProblem/Diagrams/AQuestionAboutOneName.lean)
   protect several trees against any proposed extension and distinguish the
   truth and proof addresses.
5. [TabulatingProvisionalBits](ReasonProblem/Diagrams/TabulatingProvisionalBits.lean),
   [PreparingTheRequiredAddresses](ReasonProblem/Diagrams/PreparingTheRequiredAddresses.lean),
   [APlacementForAnyFurtherSearch](ReasonProblem/Diagrams/APlacementForAnyFurtherSearch.lean),
   [EveryFiniteRecordEventually](ReasonProblem/Diagrams/EveryFiniteRecordEventually.lean),
   [OneSequenceOfFinitePlacements](ReasonProblem/Diagrams/OneSequenceOfFinitePlacements.lean)
   calculate a placement and define the sequence `trial` and the eventual weak
   relation `forecast`.
6. [FollowingAnEventualDirection](ReasonProblem/Diagrams/FollowingAnEventualDirection.lean),
   [WhatEventualDirectionsDecide](ReasonProblem/Diagrams/WhatEventualDirectionsDecide.lean),
   [WhenTwoSystemsAlwaysAgree](ReasonProblem/Diagrams/WhenTwoSystemsAlwaysAgree.lean),
   [FromBitStabilityToLawfulAnswers](ReasonProblem/Diagrams/FromBitStabilityToLawfulAnswers.lean),
   [ReadingTheEventualAnswers](ReasonProblem/Diagrams/ReadingTheEventualAnswers.lean)
   prove `totalIff`, `lawfulIff` and `forecastIff`. The case condition is
   necessary even for totality of this particular relation.
7. [TheFirstThreeRejections](ReasonProblem/Diagrams/TheFirstThreeRejections.lean),
   [TheAddressOfReflexivity](ReasonProblem/Diagrams/TheAddressOfReflexivity.lean),
   [ALegalQuestionForOneEquality](ReasonProblem/Diagrams/ALegalQuestionForOneEquality.lean),
   [OneComparisonAndConsistency](ReasonProblem/Diagrams/OneComparisonAndConsistency.lean),
   [TheTwoConditionsOnAnswers](ReasonProblem/Diagrams/TheTwoConditionsOnAnswers.lean),
   [WritingTheComparisonWithoutCalculations](ReasonProblem/Diagrams/WritingTheComparisonWithoutCalculations.lean)
   compute the first four bits. `selfTest` and `fixedQuestion` isolate
   consistency. `twoReadings` supplies both possible answers on other lawful
   systems.
8. [AChallengeAlongTheSequence](ReasonProblem/Diagrams/AChallengeAlongTheSequence.lean),
   [OnePlacementForTheWholeChallenge](ReasonProblem/Diagrams/OnePlacementForTheWholeChallenge.lean)
   compute one finite placement agreeing with every trial over a requested range
   on all bounded records. `challenge` has no proof-existence or consistency
   premise.

## Keeping All the Old Answers

[Paper](../keeping_all_the_old_answers.md)

In `Reflection.Henkin.Drawing`,
[TheObstructionWithCompletions](ReasonProblem/Diagrams/TheObstructionWithCompletions.lean)
defines the additional premise `grants`. The theorem `holds` verifies it in the
term model. The theorem `Attempt.withCompletions` gives one finite obstruction
for joint, fixed and common-parameter translations using the grants. Classical
cases are explicit in the argument about proofs.

- [NumbersAndTablesInTheModel](ReasonProblem/Diagrams/NumbersAndTablesInTheModel.lean),
  [InternalCountingByIteration](ReasonProblem/Diagrams/InternalCountingByIteration.lean),
  [RepresentedNumericalValues](ReasonProblem/Diagrams/RepresentedNumericalValues.lean),
  [CalculationsOnClasses](ReasonProblem/Diagrams/CalculationsOnClasses.lean),
  [InductionAndQuantificationOnValues](ReasonProblem/Diagrams/InductionAndQuantificationOnValues.lean)
  prove the internal iteration rule, induction and quantification over
  represented values.
  [InternalSumsAndProducts](ReasonProblem/Diagrams/InternalSumsAndProducts.lean),
  [TheOrderOfInternalNumbers](ReasonProblem/Diagrams/TheOrderOfInternalNumbers.lean),
  [InternalProductInequalities](ReasonProblem/Diagrams/InternalProductInequalities.lean)
  verify the arithmetic used to calculate with them.
- [InternalPositionsAndSums](ReasonProblem/Diagrams/InternalPositionsAndSums.lean),
  [InternalSumsAndMidpoints](ReasonProblem/Diagrams/InternalSumsAndMidpoints.lean),
  [InternalPositiveGaps](ReasonProblem/Diagrams/InternalPositiveGaps.lean),
  [FormulasForInternalPositions](ReasonProblem/Diagrams/FormulasForInternalPositions.lean),
  [ApproachInBothDirections](ReasonProblem/Diagrams/ApproachInBothDirections.lean)
  give positions, regrouping and `Fraction.approach`.
  [AgreementInTheTermModel](ReasonProblem/Diagrams/AgreementInTheTermModel.lean),
  [StabilityMargins](ReasonProblem/Diagrams/StabilityMargins.lean) give the
  preference inequalities and a common tolerance for two subjects.
- [GrammarInTheTermModel](ReasonProblem/Diagrams/GrammarInTheTermModel.lean),
  [AuxiliaryTestsAtOneTag](ReasonProblem/Diagrams/AuxiliaryTestsAtOneTag.lean),
  [InductionOnTheGrammar](ReasonProblem/Diagrams/InductionOnTheGrammar.lean),
  [IdentificationsAndContributors](ReasonProblem/Diagrams/IdentificationsAndContributors.lean)
  read the internal grammar and prove the required induction principles.
  [NumberingAnInternalStock](ReasonProblem/Diagrams/NumberingAnInternalStock.lean),
  [AssigningInternalPositions](ReasonProblem/Diagrams/AssigningInternalPositions.lean),
  [UniquenessOfInternalPositions](ReasonProblem/Diagrams/UniquenessOfInternalPositions.lean),
  [InvarianceOfInternalPositions](ReasonProblem/Diagrams/InvarianceOfInternalPositions.lean)
  supply a numbering and give every formed description a unique position
  invariant under regrouping.
- [IterationAndParticipation](ReasonProblem/Diagrams/IterationAndParticipation.lean),
  [InternalAnswerRows](ReasonProblem/Diagrams/InternalAnswerRows.lean),
  [ComparisonsWithinOneRow](ReasonProblem/Diagrams/ComparisonsWithinOneRow.lean)
  prove all the comparison requirements for one row.
  [InterpretingAQuestion](ReasonProblem/Diagrams/InterpretingAQuestion.lean),
  [ReadingTheEightComparisonLaws](ReasonProblem/Diagrams/ReadingTheEightComparisonLaws.lean)
  verify the actual eight sentences in `Reading.laws` and prove `completed` for
  all internal stocks.
- [NumberingTermsInTheModel](ReasonProblem/Diagrams/NumberingTermsInTheModel.lean),
  [UniqueCodesInTheModel](ReasonProblem/Diagrams/UniqueCodesInTheModel.lean),
  [CreationAndSupport](ReasonProblem/Diagrams/CreationAndSupport.lean),
  [PreservingOldQuestions](ReasonProblem/Diagrams/PreservingOldQuestions.lean)
  use one numbering everywhere, prove freshness and preserve the question
  domain. [AllStocksTogether](ReasonProblem/Diagrams/AllStocksTogether.lean),
  [WritingCreationAndPersistence](ReasonProblem/Diagrams/WritingCreationAndPersistence.lean)
  prove that one table works at every stock and retains the old answers.
  [OrderingThreeNames](ReasonProblem/Diagrams/OrderingThreeNames.lean),
  [WritingTheFirstDecision](ReasonProblem/Diagrams/WritingTheFirstDecision.lean)
  show how to select a table giving any of the three answers on a chosen triple.

## One Scheme for Separation and Replacement

[Paper](../one_scheme_for_separation_and_replacement.md)

The declarations are in `Reflection.SetProof.PartialImages` under
`ReasonProblem.Diagrams`.

- [TheDomainOfAPartialRule](ReasonProblem/Diagrams/TheDomainOfAPartialRule.lean),
  [TheSeparationInstanceForARelation](ReasonProblem/Diagrams/TheSeparationInstanceForARelation.lean),
  [RenamingDomainAndImage](ReasonProblem/Diagrams/RenamingDomainAndImage.lean),
  [SpecializingTheReplacementPremises](ReasonProblem/Diagrams/SpecializingTheReplacementPremises.lean),
  [UsingTheDefinedDomain](ReasonProblem/Diagrams/UsingTheDefinedDomain.lean),
  [KeepingExactlyTheSameOutputs](ReasonProblem/Diagrams/KeepingExactlyTheSameOutputs.lean),
  [AnImageOfTheOriginalDomain](ReasonProblem/Diagrams/AnImageOfTheOriginalDomain.lean),
  [TwoFormsOfReplacement](ReasonProblem/Diagrams/TwoFormsOfReplacement.lean)
  give deductions between the two forms of Replacement.
- [TheInputSetAsAnExtraParameter](ReasonProblem/Diagrams/TheInputSetAsAnExtraParameter.lean),
  [ReadingAPartialImage](ReasonProblem/Diagrams/ReadingAPartialImage.lean),
  [TheInputSetInSeparation](ReasonProblem/Diagrams/TheInputSetInSeparation.lean),
  [APartialIdentity](ReasonProblem/Diagrams/APartialIdentity.lean),
  [SeparationFromPartialImages](ReasonProblem/Diagrams/SeparationFromPartialImages.lean),
  [OneSchemeOrTwo](ReasonProblem/Diagrams/OneSchemeOrTwo.lean) cover the
  explicit place for the original set, the converse proof of Separation, and the
  interpretation at arbitrary assignments. See `useInput`, `recover`,
  `separate`, `partialAtAssignment`, `testAtAssignment` and `sameSchemes`.
- [ThreeFormatsForTheSchemes](ReasonProblem/Diagrams/ThreeFormatsForTheSchemes.lean),
  [CitationsUnderBinders](ReasonProblem/Diagrams/CitationsUnderBinders.lean),
  [PlansForIndividualMatrices](ReasonProblem/Diagrams/PlansForIndividualMatrices.lean),
  [LiftingACitationPlan](ReasonProblem/Diagrams/LiftingACitationPlan.lean),
  [ConvertingCitations](ReasonProblem/Diagrams/ConvertingCitations.lean)
  translate each citation with any number of bound parameters.
- [WritingConvertedPremises](ReasonProblem/Diagrams/WritingConvertedPremises.lean),
  [RewritingAllThePremises](ReasonProblem/Diagrams/RewritingAllThePremises.lean),
  [TranslatingAProofWriting](ReasonProblem/Diagrams/TranslatingAProofWriting.lean),
  [UsingOnlyPartialReplacement](ReasonProblem/Diagrams/UsingOnlyPartialReplacement.lean)
  give `Rewrite.translate` and `Rewrite.preserves`. The result covers every
  target and every proof writing. See `toPartial`, `toTotal`, `makeExplicit` and
  `makeImplicit`.
- [TheSameConsistencyQuestion](ReasonProblem/Diagrams/TheSameConsistencyQuestion.lean),
  [EightAxiomsAndOneScheme](ReasonProblem/Diagrams/EightAxiomsAndOneScheme.lean),
  [TestingTheSameInterpretation](ReasonProblem/Diagrams/TestingTheSameInterpretation.lean)
  give `oneQuestion`, `twoQuestions`, `shortProof`, `sameInterpretation`,
  `sameReading` and `shortCondition`. The last result uses the relative reading.
  For `ordinaryCondition` we assume cases on proof existence.

The audit runs proof conversions involving two parameters and a rule with no
outputs. The programs translate between local readers. PaperLib supplied a
convention for stating the schemes. No PaperLib module is a dependency.

## What Can a Finite Record Force?

[Paper](../finite_records.md)

The argument uses infinite reasoning, including the space representation
theorem, ordinary compactness and conventional computability. One completion of
each record works against every proposed recognizer. There is no assertion that
the Observer can select that completion.

- [Preserve](ReasonProblem/FiniteRecord/Preserve.lean) and
  [Determination](ReasonProblem/FiniteRecord/Determination.lean) reduce the
  record to rational inequalities and isolate one solution by convexity. See
  [Comparison](ReasonProblem/FiniteRecord/Comparison.lean) for the two weak
  directions and [Ties](ReasonProblem/FiniteRecord/Ties.lean) for exact zeros.
- [Box](ReasonProblem/FiniteRecord/Box.lean) and
  [Mesh](ReasonProblem/FiniteRecord/Mesh.lean) prove both directions of the
  finite certificate test. [Tests](ReasonProblem/FiniteRecord/Tests.lean),
  [Enumeration](ReasonProblem/FiniteRecord/Enumeration.lean),
  [Rational](ReasonProblem/FiniteRecord/Rational.lean) and
  [Search](ReasonProblem/FiniteRecord/Search.lean) prove computability of the
  actual grid check. [Signs](ReasonProblem/FiniteRecord/Signs.lean) proves
  termination.
- [Uniform](ReasonProblem/FiniteRecord/Uniform.lean) gives one program for all
  permitted comparisons, using [Shares](ReasonProblem/FiniteRecord/Shares.lean).
  [Programs](ReasonProblem/FiniteRecord/Programs.lean) simulates adaptive rules.
  [Limits](ReasonProblem/FiniteRecord/Limits.lean) proves `exactly` and
  `no_record`. [Table](ReasonProblem/FiniteRecord/Table.lean) gives the fixed
  implementation.
- [Walking](ReasonProblem/FiniteRecord/Walking.lean) and
  [Observation](ReasonProblem/FiniteRecord/Observation.lean) apply the result to
  the actual reader, without restricting the input system to the family used to
  prove existence.

## When Two Completions Are Possible

[Paper](../when_two_completions_are_possible.md)

[Examples](ReasonProblem/Freedom/Examples.lean) gives the general theorem
`arbitrary` for any family of records and a one-entry instance. The
[reader](ReasonProblem/Freedom/Read.lean), including the batch and its
reconstruction proof, is in the strict core. The existence proof ranges over all
completions and uses real completeness.

- [Ratio](ReasonProblem/Freedom/Ratio.lean),
  [Mix](ReasonProblem/Freedom/Mix.lean) and
  [Path](ReasonProblem/Freedom/Path.lean) give the interval of ratios preserving
  all common answers and the sign formula for arbitrary questions.
- [Threshold](ReasonProblem/Freedom/Threshold.lean) and
  [Windows](ReasonProblem/Freedom/Windows.lean) check expression formation and
  Participation. [Nested](ReasonProblem/Freedom/Nested.lean),
  [Patterns](ReasonProblem/Freedom/Patterns.lean) and
  [Size](ReasonProblem/Freedom/Size.lean) prove `realize`, `dichotomy` and
  `size`.
- [Together](ReasonProblem/Freedom/Together.lean) gives both exact bounds for
  one reader in `together`. [Half](ReasonProblem/Freedom/Half.lean),
  [Lower](ReasonProblem/Freedom/Lower.lean) and
  [Upper](ReasonProblem/Freedom/Upper.lean) treat adaptive strategies.
  [Across](ReasonProblem/Freedom/Across.lean) and
  [Batch](ReasonProblem/Freedom/Batch.lean) prove the batch lower bound.
- [Bounded](ReasonProblem/Freedom/Bounded.lean) proves the criterion for a
  uniform bound for every terminating strategy.
  [Forced](ReasonProblem/Freedom/Forced.lean) proves why no consistent finite
  extension forces an uncomputable pattern.

## The Real Line from Possible Answers

[Paper](../the_real_line_from_possible_answers.md)

[Request](ReasonProblem/Continuum/Request.lean),
[Scan](ReasonProblem/Continuum/Scan.lean) and
[Transform](ReasonProblem/Continuum/Transform.lean) are finite instructions.
[Order](ReasonProblem/Continuum/Order.lean) passes the same strict check but its
`least` reasons over a whole family. [Line](ReasonProblem/Continuum/Line.lean)
supplies actual lawful systems. Read `complete` for the least upper bound on
systems and [Suprema](ReasonProblem/Continuum/Suprema.lean) for the complete
order.

[Rational](ReasonProblem/Continuum/Rational.lean) checks spellings.
[Grid](ReasonProblem/Continuum/Grid.lean) proves termination,
[Sequence](ReasonProblem/Continuum/Sequence.lean) identifies equal readings and
[Approach](ReasonProblem/Continuum/Approach.lean) proves recovery.
[Arithmetic](ReasonProblem/Continuum/Arithmetic.lean) transports the field laws
for rational sequences. The audit checks this argument and
[Convergence](ReasonProblem/Continuum/Convergence.lean) and
[Crossing](ReasonProblem/Continuum/Crossing.lean) for dependencies on `Real`.
[Comparison](ReasonProblem/Continuum/Comparison.lean) gives the external ordered
field identification.

[Neighborhood](ReasonProblem/Continuum/Neighborhood.lean) and
[Exact](ReasonProblem/Continuum/Exact.lean) characterize finite evidence.
[Affine](ReasonProblem/Continuum/Affine.lean) reduces necessity to two
questions. In [Strategy](ReasonProblem/Continuum/Strategy.lean), `possible_iff`
covers arbitrary deterministic comparison strategies and proves the converse by
running the reader.

## What Can One System Describe?

[Paper](../what_one_system_can_describe.md)

[Names](ReasonProblem/Higher/Names.lean) and
[Bundle](ReasonProblem/Higher/Bundle.lean) prove that the input presentation
preserves finite evidence. [Loop](ReasonProblem/Higher/Loop.lean) and
[Control](ReasonProblem/Higher/Control.lean) give strict instructions.
[Trials](ReasonProblem/Higher/Trials.lean) and
[Tables](ReasonProblem/Higher/Tables.lean) connect the finite test to the table
specified in the proof. [Expand](ReasonProblem/Higher/Expand.lean) and
[Execution](ReasonProblem/Higher/Execution.lean) execute the trials by permitted
comparisons. Read `classification` and `fixed` in
[Classification](ReasonProblem/Higher/Classification.lean) for arbitrary
deterministic strategies. [Example](ReasonProblem/Higher/Example.lean)
distinguishes recognition from decision.

[Unpair](ReasonProblem/Higher/Unpair.lean) and
[Try](ReasonProblem/Higher/Try.lean) give strict steps for rational outputs.
[Reports](ReasonProblem/Higher/Reports.lean) checks coverage.
[Approximate](ReasonProblem/Higher/Approximate.lean),
[OutputRule](ReasonProblem/Higher/OutputRule.lean),
[TryTree](ReasonProblem/Higher/TryTree.lean) and
[Return](ReasonProblem/Higher/Return.lean) establish necessity and execute the
search. [Characterization](ReasonProblem/Higher/Characterization.lean) gives
both implications and [Values](ReasonProblem/Higher/Values.lean) applies them to
functions on the derived line.

[Capacity](ReasonProblem/Higher/Capacity.lean) and
[Separation](ReasonProblem/Higher/Separation.lean) show the limit on names.
[Diagonal](ReasonProblem/Higher/Diagonal.lean) is an unrestricted proof that
also passes the strict dependency check.

## Quantifying over Possible Systems

[Paper](../quantifying_over_possible_systems.md)

The main results use infinite reasoning.
[Row](ReasonProblem/Quantifiers/Row.lean) is the finite control for a **single**
search and is in the strict core. [Run](ReasonProblem/Quantifiers/Run.lean),
`execution`, proves its exact behavior on the supplied three-individual
representation.

- [Range](ReasonProblem/Quantifiers/Range.lean), `admitted`, characterizes
  sequences of all answers by prefix consistency and Stability.
  [Systems](ReasonProblem/Quantifiers/Systems.lean) proves `full` and `given`
  for the actual domains.
  [Difference](ReasonProblem/Quantifiers/Difference.lean) exhibits two different
  catalogues with the same reader replies.
- [Transfer](ReasonProblem/Quantifiers/Transfer.lean), `At` and `across`, uses
  only quantifiers over the given systems in the definition of the levels.
  [First](ReasonProblem/Quantifiers/First.lean) proves `first`.
  [Converse](ReasonProblem/Quantifiers/Converse.lean) proves `separation`,
  `exactly` and `two_sides` using
  [simultaneous](ReasonProblem/Quantifiers/Consistent.lean).
  [Verification](ReasonProblem/Quantifiers/Verification.lean), `ordinary`, gives
  the equivalence for actual runs.
- [Interpreter](ReasonProblem/Quantifiers/Interpreter.lean) proves `describes`
  and `diagonal_denial`. See
  [characterization](ReasonProblem/Quantifiers/Systems.lean) for the exact
  criterion, [common_level](ReasonProblem/Quantifiers/Countable.lean) and
  [unbounded_union](ReasonProblem/Quantifiers/Beyond.lean) for countable
  combinations.
- [Marked](ReasonProblem/Quantifiers/Marked.lean), `concrete` and
  `under_prescription`, gives the lower bound for the question about rows.
  [Example](ReasonProblem/Quantifiers/Example.lean), `transformation` and
  `finite_only`, gives the reduction on actual systems and the example where all
  finite lists pass separately.

## When Can the Observer Find the Evidence?

[Paper](../searching_without_a_prepared_table.md)

[The comparison programs](ReasonProblem/FiniteRecord/Programs.lean) access the
supplied system by permissible questions. A finite description of a test list
specifies each row by ordinary computation.
[The equivalences](ReasonProblem/Recognition/Exact.lean) require a permissible
question for unused entries.
[The construction](ReasonProblem/Recognition/Scan.lean) reads rows until
success. [The converse](ReasonProblem/Recognition/Transcripts.lean) turns any
finite accepting execution into a row, including the exact answers to adaptive
questions.

[Recovering descriptions](ReasonProblem/Recognition/Recover.lean) checks the
equivalence between calculating contributions and giving legal Collection
instructions. [One table](ReasonProblem/Recognition/Device.lean) calculates the
initial state and every successive instruction with two finite parameters.
[The execution proof](ReasonProblem/Recognition/Replay.lean) uses actual device
outputs and the answer supplied in the same system. It claims no preservation of
work or memory.

[The classifications](ReasonProblem/Recognition/Boundary.lean) concern each
property separately, on arbitrary promised families, even if no questions are
possible. They use classical choice in the surrounding proof.
[Countability](ReasonProblem/Recognition/Countable.lean) and
[diagonalization](ReasonProblem/Recognition/Diagonal.lean) rule out both signs
of recognition for one property in each failure case.
[Uniform requests](ReasonProblem/Recognition/Requests.lean) need a separate
qualification. [The trial theorem](ReasonProblem/Recognition/Sufficient.lean)
uses
[simulation of all legal comparisons](ReasonProblem/Recognition/Uniform.lean).
[The examples](ReasonProblem/Recognition/Examples.lean) use Mathlib's halting
theorem and the earlier proof about arithmetic truth. The dependency audit
checks these program comparisons in the surrounding mathematics and tests the
finite arithmetic on sample descriptions.

## The Requirements of a Mathematical Problem

[Paper](../the_requirements_of_a_mathematical_problem.md)

- [Requirements](ReasonProblem/Requirements.lean) defines a problem by its
  permitted results. `fibers` and `cover` characterize sufficient distinctions.
  `all_distinctions` compares every possible grouping for two problems. `row`
  specializes to a single correct result. `joint_image` and `recode` handle
  redundant presentations. `must_differ` concerns facts that cannot all stay
  fixed. `Solves.shared`, `Solves.finite` and `semantic_iff` allow multiple
  possible states and outcomes.
- [Effects](ReasonProblem/Effects.lean) fixes a number of retained states.
  `find_conflict` extracts a minimal set of facts that cannot all stay fixed.
  `hit` characterizes exactly which permissions to change facts suffice.
  `conflict_recode` proves invariance under separate surjective presentations.
- [Stock](ReasonProblem/Stock.lean) uses actual systems of Similarity judgments.
  `unique` and `capacity` apply to every legal final configuration. `initial`
  and `feasible` supply legal witnesses by the converse representation theorem.
  `group`, `tradeoff`, `recoded` and `outcomes` give the sharp bounds.
  `transcript` spells out the added condition for counting ternary answers.
  These results concern possible endpoints. They grant the Observer no
  instruction for placing individuals at coordinates.
- [GCD](ReasonProblem/GCD.lean) proves `same` and `criterion` for all positive
  first operands and all finite menus of positive second operands. `easier`
  compares any two menus. `count` and `required` give the exact state
  requirement and its consequence for arbitrary correct completions.
  `example_menu` checks the eight states for 6 and 10.

The use of choice selects witnesses to statements about sets of solutions.
Computability of those choices is outside the statements.

## Counting before space

[The research note](../counting.md) compares descriptions of Creation.

- [Counting](ReasonProblem/Counting.lean) compares final matchings and finite
  registers in `matching_iff`. See `induction`, `recursion`, `exact_register`
  and `descends` for the resulting counts and their functions. Theorems
  `disjoint` and `pairs` interpret addition and multiplication before the
  comparison with natural numbers in `standard`.
- [CountingSpace](ReasonProblem/CountingSpace.lean) proves `realizable` for
  every such history using the space paper's continuation theorem. The same
  module gives the register interpretation in `count_object`.
  [Stages](ReasonProblem/Stages.lean) gives an alternative naming by stages in
  `one_history` and `finite_diagram`. These statements concern descriptions in
  the proof. They confer no access to past stages.
