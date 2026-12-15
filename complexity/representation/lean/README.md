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

## Certifying optimality and its construction cost

The following results are in `ReasonRepresentation.Optimality`.

- `box_size` counts patterns agreeing on fixed signs. `accepts` and `rigidity`
  show that when there are exactly $2^{n-g}$ yes cases, a single accepting path
  of at most $g$ reads forces the whole yes class to be given by fixing $g$
  signs. `optimal_iff` proves both directions of §8.2, including the matching
  procedure. The [finite check](../check_optimality.py) separately exercises the
  recursion of §8.3.
- `Source` gives the two properties of the original yes cases used in §9.
  `missed` proves that every position missed by preparation must survive
  unchanged and belong to every accepting certificate on the result. `coverage`
  counts distinct positions across a conversion and a reader.
- `preparation` obtains one input forcing both lower bounds for every
  execution-optimal representation. `repeated_lower` gives the combined lower
  bound for any list of at least $2g+1$ readers. It counts final changed
  positions as a lower bound on writes.
- `Groups.source` establishes the two source properties for groups of size
  $d>g$. `Groups.undo`, `Groups.read_column` and `Groups.class_size` check the
  reversible assignment, its interpretation and the count of yes cases.

The accounting for physical Changes, the passage from arbitrary Collection
questions to inspections on common drawings and the matching schedules are given
in the paper.

## Changing how the prescription is written

In §10 the tests are execution requirements on a procedure. The definitions in
`ReasonRepresentation.Prescription` import the
[algorithm paper's binary listings](../../algorithm/lean/ReasonAlgorithm/Description.lean).

- `Offers` requires one competitor for the entire list. `Matches` fixes one
  replacement per source competitor. `transfer` proves their exact relationship
  with a bound on the length of the list. Its proof counts all eligible target
  listings, allowing invalid listings and repeated meanings.
- `joint` uses all three action counts on every permitted run and requires a run
  to exist. `work_bound` and `minimum_bound` transfer attainable work limits and
  finite minima through a size cutoff. `length_bound` compares the shortest
  lengths at a given work limit.
- `Sharp.scanned` and `Sharp.repeated` evaluate the two kinds of read trees.
  Only the finite list of named roles is queried. `enough` proves the shorter
  lists always transfer, `sharp` exhibits failure and `relax` proves both ways
  to restore the guarantee.
- `eligible` filters competitors mathematically. `expansion_matches` transfers
  every test of the expanded procedure. The
  [two table conventions](../../description/lean/README.md) apply it.
  `strip_wrap`, `recode_iff` and `unchanged` check the reversible prefix
  convention, including rejection of incorrectly prefixed strings. `shortest`
  and `beyond_affine` check the exact minimum and the growth of the example.

## Preserving every execution budget

The results for §11 are in `ReasonRepresentation.Frontier`.

- `feasible` takes a decoder and a profile for each procedure. `invariant` shows
  that relisting the same procedures preserves all attainable budgets.
  `one_budget` assigns any desired shortest length to one attainable budget.
- `unavoidable` and `reduce` prove that any finite selection retaining every
  feasible budget must include the whole frontier and that the frontier then
  suffices. `determined` compares two such sets of budgets. `finite_basis`
  supplies the finiteness and coverage conditions for well-quasi-ordered costs.
- `required` counts the distinct profiles available from short listings.
  `abbreviate` and `same_alias` retain the old prescriptions with a longer
  prefix. `capacity` uses this construction for the exact criterion of §11.3 in
  any partial order. `finite_capacity` specializes it to well-quasi-orders.
- `action_limits` identifies the three finite limits on every actual run,
  including the existence of a run on every tested input. `action_capacity`
  covers the extended triples allowing infinity. `tests` treats arbitrary
  simultaneous requirements as bounds on sets of failures. `no_minimum` checks
  the abstract counterexample in §11.4.

## Trying a finite table

From the representation directory, run `python3 check_optimality.py` to test all
256 binary tables on three signs and the two-group example. To compare a
particular table with the best encoding, use one character per pattern in
alphabetical order. For example, run
`python3 check_optimality.py 1001000000001001` for the four yes cases in §8.2.
The comparison is for execution on a supplied arrangement. The table alone
doesn't specify the cost of constructing it from some other input.

Add the corresponding zero-based index of each pattern in the new representation
to check the preparation cost of §8.4. For example,
`python3 check_optimality.py 1010 --encoding 1 0 2 3` interchanges AA and AB.
The table is in the new order. Preparing this representation from the original
one takes three actions in the worst case and reading it takes one. The
recursion and its weighted version are proved in the paper.
