# ReasonCost

Proofs for
[The Cost of Running a Program on a Computer](../the_cost_of_running_a_program_on_a_computer.md).
The project imports
[ReasonSpace](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/README.md)
and [ReasonComputation](../../../computation/lean/README.md). The separate
[query project](../../query/lean/README.md) counts elementary questions under a
supplied strategy.

The procedures in §§2–7.3 leave every old relationship fixed. The storage lower
bound uses the fact that each placement adds an individual. See the
[algorithm paper](../../algorithm/the_cost_of_an_algorithm.md) for the cost of
reusing individuals with Change.

## Checking the proofs

From this directory with the pinned toolchain, run

```sh
lake exe cache get
lake build
lake test
```

[CostAudit](CostAudit.lean) checks the stream reader's universality statement,
the inequalities for scan costs and the complete two-scan example in §5.4. It
checks transitive axiom dependencies for declarations in `ReasonCost`, allowing
propositional extensionality, classical choice and quotient soundness.

For a kernel replay of each module, run

```sh
for file in ReasonCost/*.lean; do
  lake env leanchecker -v "ReasonCost.$(basename "$file" .lean)" || exit 1
done
```

## From construction to execution

- [History](ReasonCost/History.lean) proves `Plan.realize`. Each step places
  exactly one fresh individual by two ties. A plan on a represented stock gives
  a preserving space history and an exact cardinality increase.
- [Frames](ReasonCost/Frames.lean) proves the six-copying-step construction and
  the conditions for a seventh placement. The proof records which operands are
  present and why the target is vacant.
- [Stack](ReasonCost/Stack.lean) proves `initial`, `read`, `push` and `pop`.
  These relate the frame invariant to the numerical condition for the ordinary
  three-way comparison and to the legal placement plans. `compatible` relates
  pairs of binary choices to the earlier word encoding.
- [Reader](ReasonCost/Reader.lean) processes the program streams, proves
  `scan_eq` for arbitrary books and rows, and transports the universality
  theorem to this reader.
- [Costs](ReasonCost/Costs.lean) defines the work, depth and stock increments
  for sequential and forked traces. `Counts.limits` proves the inequalities from
  the per-scan accounting formulas.
- [Execution](ReasonCost/Execution.lean) counts the pages, letters and missing
  operands for each scan. `measured_eq` proves agreement with the stream reader.
  `measured_result` and `measured_universal` include the final stop check.
  `run_bounds` bounds work and creations in terms of the book width and number
  of replacements.

## Which costs are necessary?

- [Resolution](ReasonCost/Resolution.lean) bounds the coefficients of
  constructed points at each level. `Probe.same` proves indistinguishability for
  both comparison forms, including ties. `resolution` gives the necessary
  numerical inequality for a finite tree of such probes.
- [Reuse](ReasonCost/Reuse.lean) checks §7.4. `work` verifies the
  dispatch-inclusive cost of $d$ doublings. `encoded` relates the two inputs to
  the frame encoding. `four` proves the comparisons, vacancy at each doubling,
  the final answer and the number of updates using two alternating roles. The
  interpretation of each doubling by the two ties and the extension of the level
  argument are in the paper.
- [Limit](ReasonCost/Limit.lean) uses the fixed-point theorem for the program
  numbering from the computation paper. `misses` takes a sound bounded
  simulation and the effectiveness of its modified answer as hypotheses.
  `shortcut` verifies that returning zero directly on the resulting code
  preserves the numerical evaluator.

The connections between these levels are spelled out in the paper. In particular
the stream reader uses lists to specify the effects of stack operations. Its
translation to individual dispatches and the cost of those dispatches are proved
in the text. The trace datatype accounts for given compositions. It doesn't
decide when parallel branches are legal. The graph interpreter in §6, the
reduction of arbitrary procedures to probes in §7 and the bounded simulator and
competing evaluator in §8 are also paper proofs.
