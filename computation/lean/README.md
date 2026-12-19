# Lean checks for the computation papers

- [Computation on a Line](#computation-on-a-line)
- [Computing with Three Individuals](#computing-with-three-individuals)

## Computation on a Line

Lean companion to [Computation on a Line](../computation_on_a_line.md) and its
[mathematical formalization](../formalized.md). The dependency on
[ReasonSpace](../../space/lean/ReasonSpace/README.md) uses the current space
library in this repository.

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
