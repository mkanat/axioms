# ReasonComputer

Lean proofs for [A Computer on a Line](../computer_on_a_line.md) and its
[mathematical formalization](../formalized.md). The package imports
[ReasonSpace](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/README.md)
and [ReasonComputation](../../computation/lean/README.md) from this repository.

## Checking the proofs

From this directory with the pinned Lean toolchain, run

```sh
lake exe cache get
lake build ReasonComputer.Questions ReasonComputer.Example
lake build
lake test
```

The first build target checks the reader, finite question tree and worked
example independently of the computing-power proof.
[ComputerBoundary](ComputerBoundary.lean) fails if those imports make the source
transition, compiler or numerical interpreter available.
[ComputerAudit](ComputerAudit.lean) checks universality, restart and anonymous
recovery. It audits transitive axiom dependencies in the `ReasonComputer`
namespace, permitting propositional extensionality, classical choice and
quotient soundness.

For individual kernel replays, run

```sh
for file in ReasonComputer/*.lean; do
  lake env leanchecker -v "ReasonComputer.$(basename "$file" .lean)" || exit 1
done
```

## From comparisons to one placement

- [Line](ReasonComputer/Line.lean) proves `boot`, `construct` and `append`. Each
  symbol adds one individual by the two midpoint decisions.
- [Read](ReasonComputer/Read.lean) proves invariance of the ordered places and
  tape under every relabeling that preserves individual comparisons.
- [Observe](ReasonComputer/Observe.lean) characterizes a reading by tests on the
  old labels. `reading_exists` and `reading_sound` verify it.
- [Record](ReasonComputer/Record.lean) defines the book encoding, draft, last
  complete row and `tick`. Both the matched and replacement words are read from
  the tape.
- [Reader](ReasonComputer/Reader.lean) implements `move`. The reader takes no
  equality operation on individuals. `picks` pairs each candidate with the
  remaining stock to form the two neighbor tests. `move_correct` and
  `stop_correct` cover both kinds of answer.
- [Questions](ReasonComputer/Questions.lean) proves `legal_choice` and
  `tree_bound`. Each internal node tests three distinct existing individuals. A
  leaf either names the pair to use or stops. `run_congr` proves that the run
  depends only on answers at distinct triples, even if the rest of the supplied
  table is arbitrary. `legal_choice_distinct` proves correctness under exactly
  that assumption.
- [Example](ReasonComputer/Example.lean) checks all 30 placements of the
  four-page reversal of **BAD**, including a handoff within a row.

## From placements to runs

- [Simulation](ReasonComputer/Simulation.lean) proves `finish_row` and
  `simulation` for any literal book.
- [Machine](ReasonComputer/Machine.lean) defines `Pulse` on two displays.
  `unique_choice`, `one_pulse`, `execution`, `restart` and `exact_size` verify
  the relation independently of universality.
- [Universal](ReasonComputer/Universal.lean) imports the comparison theorem.
  `universal` fixes a book before choosing a program or argument. `handoff`
  allows relabeling after any finite prefix. `unbounded` proves the existence of
  arbitrary finite prefixes on undefined inputs. `two_starts` shows why
  designated inputs matter in the first paper.
