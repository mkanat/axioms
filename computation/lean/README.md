# Lean checks for the computation papers

- [Computation on a Line](#computation-on-a-line)
- [Computing with Three Individuals](#computing-with-three-individuals)
- [Finite Evidence and Computation](#finite-evidence-and-computation)
- [How Far Must a Rule Look?](#how-far-must-a-rule-look)
- [Which Programs Name a Number?](#which-programs-name-a-number)
- [When Can the Observer Find the Evidence?](#when-can-the-observer-find-the-evidence)

## Computation on a Line

Lean companion to [Computation on a Line](../computation_on_a_line.md) and its
[mathematical formalization](../formalized.md). The dependency on
[ReasonSpace](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/README.md)
uses the current space library in this repository.

### Checking the proofs

Run in this directory using the pinned Lean and mathlib versions.

```sh
lake exe cache get
lake build ReasonComputation.Runs
lake build
lake test
```

The first build target checks the construction separately.
[Boundary](Boundary.lean) fails if that import supplies the Turing machine
transition, the source compiler or the numerical interpreter.
[ComputationAudit](ComputationAudit.lean) checks preparation and the quantifier
order of universality. It audits transitive axiom dependencies of declarations
in `ReasonComputation`, permitting propositional extensionality, classical
choice and quotient soundness.

For individual kernel replays, run

```sh
for file in ReasonComputation/*.lean; do
  lake env leanchecker -v "ReasonComputation.$(basename "$file" .lean)" || exit 1
done
```

### Construction

- [Line](ReasonComputation/Line.lean) starts with the seed pair, defines the
  four letters and verifies the two midpoint tests and quarter comparisons.
- [Stack](ReasonComputation/Stack.lean) proves that every predecessor has an
  existing label. `top_correct`, `push_correct` and `pop_correct` verify the
  word operations. The first ordinary comparison in `top` detects an empty word
  on a tie. `right_iff` verifies its reverse weak direction.
- [Controller](ReasonComputation/Controller.lean) defines a page as two rows of
  literal words. `next` selects the first matching page and replaces its six
  beginnings. No function interpreting a machine instruction is an argument to
  `next`.
- [Runs](ReasonComputation/Runs.lean) proves `match_iff`, `put_word`,
  `check_page`, `prepare`, `realize` and `depth_bound` for designated points.
  The [computer paper](../../computer/) puts the designations and page order on
  the line as well.

### Comparison proof

- [Window](ReasonComputation/Window.lean) introduces the comparison machine.
  `window` proves that unexamined suffixes can be reattached unchanged.
- [Comparison](ReasonComputation/Comparison.lean) proves that the restricted
  configurations form a finite set. `compile` associates a book of literal words
  with a source program. `sound`, `complete` and `compiled` prove exact one-step
  correspondence.
- [Universal](ReasonComputation/Universal.lean) proves the two finite path
  directions, injective output decoding and universality of a single book chosen
  before the function or its inputs. The universal book is specified by an
  existence proof.

## Computing with Three Individuals

[Paper](../reading_and_writing_collections.md) ·
[Dependency audit](../../math/lean/ProblemAudit.lean)

These eight modules use the mathematics library's proofs about Collections and
the line machine's universality theorem. Later mathematics papers import them in
turn. The [math project](../../math/lean/lakefile.toml) builds them under their
original `ReasonProblem` module names so the line machine can remain independent
of that project.

From this directory, run

```sh
lake -d ../../math/lean build ThreeIndividuals
lake -d ../../math/lean test
```

The first command checks this paper. The second runs the shared audit, including
the check that the simulation uses the literal controller and the new Similarity
question without depending on the line's stored points.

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

## Computability

The four papers below share arithmetic definitions with the mathematics papers.
Build their proofs from this directory with the same pinned toolchain.

```sh
lake -d ../../math/lean build Computability
lake -d ../../math/lean test
```

The [shared audit](../../math/lean/ProblemAudit.lean) checks both source
directories and the dependencies between the constructions and their comparisons
with ordinary computation.

### Finite Evidence and Computation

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

### How Far Must a Rule Look?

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

### Which Programs Name a Number?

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

### When Can the Observer Find the Evidence?

[Paper](../searching_without_a_prepared_table.md)

[The comparison programs](../../math/lean/ReasonProblem/FiniteRecord/Programs.lean)
access the supplied system by permissible questions. A finite description of a
test list specifies each row by ordinary computation.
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
