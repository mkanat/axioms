# ReasonComputation

Lean companion to [Computation on a Line](../computation_on_a_line.md) and its
[mathematical formalization](../formalized.md). The dependency on
[ReasonSpace](../../space/lean/ReasonSpace/README.md) uses the current space
library in this repository.

## Checking the proofs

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

## Construction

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

## Comparison proof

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
