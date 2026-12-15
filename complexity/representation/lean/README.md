# Lean checks for The Cost of Representation

[Paper](../the_cost_of_representation.md) · [Source](ReasonRepresentation.lean)
· [Audit](RepresentationAudit.lean)

The project imports the
[relationships proofs](../../relationships/lean/README.md). Run these commands
in this directory with the pinned toolchain.

```sh
lake exe cache get
lake build
lake test
lake env leanchecker -v ReasonRepresentation
```

## Questions and simulations

A `Test` asks for one preference at a time. `Test.run` returns the report and
`Test.path` lists every inspected position, including repetitions.
`Test.restrict` applies `ReasonRelationships.one_sign` to a finite family of
questions about Collections. On the resulting valid drawings it converts a
ternary tree to a test on signs preserving the report and read count. Even a
constant question can be assigned a redundant inspection.

`Test.simulate` replaces the reads in a target procedure by adaptive tests in a
source representation. It proves the report is unchanged and the work is bounded
by the target work times the maximum cost of a replacement. The choice of the
most expensive single sign as a matching report is in §4.

## Counting cases

`Test.blocks` proves that when membership depends only on a specified set of
positions, the number of patterns in the set is a multiple of the number of
assignments to the remaining positions. `Test.divisible` applies this result
along a tree of bounded read count. Its induction allows repeated inspections
and unreachable branches.

`pack` starts with a finite set of cases and the divisibility hypothesis on the
size of each report class. It constructs a bijection to pairs consisting of a
prefix and a suffix. The correct report is a function of just the prefix. The
arrangement forcing any specified intermediate read count in §5.2 is in the
paper.

## Paying for conversion

- `sensitive` proves that changing any one original sign reverses parity.
  `involution` proves the assignment that replaces one sign by parity is its own
  inverse. `Test.all_reads` proves the direct lower bound on each path of a
  correct test on signs.
- `Test.after` models the effect of a conversion branch by leaving some
  positions untouched and prescribing signs at the others. `Test.must_read`
  shows that a position the converter misses must survive and be inspected by
  the reader.
- `Test.overlap` finds one input forcing a changed sign and at least one
  repeated inspection across the two stages when the reader would fail on an
  original pattern. `Test.tradeoff` obtains that hypothesis from a strict
  reduction in the worst-case read budget.
- `Test.repeated` proves the repeated-use lower bound for one fixed reader. It
  charges a single imposed decision when the final pattern changes, a lower
  bound on the actual number of decisions.

The common drawings before and after Change, the reduction of interleaved writes
to terminal prescriptions, the matching conversion procedures and the case of
different independent readers are justified in the paper. The audit checks the
transitive dependencies of the project's safe declarations for axioms beyond
propositional extensionality, classical choice and quotient soundness.
