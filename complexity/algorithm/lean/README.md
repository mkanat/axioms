# ReasonAlgorithm

Lean results for [The Cost of an Algorithm](../the_cost_of_an_algorithm.md). The
project uses
[ReasonSpace](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/README.md)
and [ReasonComputation](../../../computation/lean/README.md).

## Checking the proofs

From this directory with the pinned Lean toolchain, run

```sh
lake exe cache get
lake build
lake test
```

[AlgorithmAudit](AlgorithmAudit.lean) checks the lower bound, the action count
with arbitrary natural-number prices, and the fixed-procedure specialization. It
audits transitive axiom dependencies in `ReasonAlgorithm`, allowing
propositional extensionality, classical choice and quotient soundness.

For individual kernel replays, run

```sh
for file in ReasonAlgorithm/*.lean; do
  lake env leanchecker -v "ReasonAlgorithm.$(basename "$file" .lean)" || exit 1
done
```

## Action counts and the lower bound

- [Actions](ReasonAlgorithm/Actions.lean) has no imports. It counts reads,
  imposed decisions and creations on a supplied run. `weighted` proves the
  separate formula for an arbitrary natural-number price for each action, with
  `total` giving the unit-price case. It verifies the triangle costs and the
  count, depth and peak stock of the parallel construction for an arbitrary list
  of outcomes. The order of this list is immaterial to all three formulas. For
  §§3.5–3.6, `stages` adds the action counts and depths of two consecutive runs
  and passes on the stock. `remaining` checks each budget against the actual
  construction run and its continuation. `same_budgets` proves equality of
  feasible budgets when cutting every combined procedure gives a valid
  construction and every construction can finish by reporting existing roles.
  The paper specifies the permitted runs and the information passed between
  stages.
- In the same file, `Verifies` specifies the verdict on all supplied runs of
  each proposal, including incorrect ones. `accept_iff`, `reject_iff` and
  `same_verdict` check the two outcomes and their separation. `three_stages`
  accounts for the actual construction, execution and verification runs.
  Termination of the underlying procedures and the two-read midpoint lower bound
  are arguments in the paper.
- [Change](ReasonAlgorithm/Change.lean) proves `writable_answers` for any
  answers on finite descriptions satisfying the space paper’s
  [Rules](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Language/Comparisons.lean).
  Either strict preference can be imposed while preserving every comparison
  whose three descriptions omit the selected individual. The proof uses
  `writable` and `FixedExcept` on the corresponding lists of shares. The
  permission to make the transition is
  [Change](../../../time/relational_foundations_of_observable_time.md#22-change-and-rule-governed-creation).
  `Gains.bound` proves $C+U\geq n$ for the witness counts of §4.4, using
  `Extends` for creations and `FixedExcept` for updates away from the anchors.
  The projection forgets every action that leaves the count unchanged except
  creations and updates. Only the decisions of an update count toward work.
  `Gains.work` derives the work lower bound given a nonempty specification for
  every Change. `writes_bound` verifies work and peak stock for a supplied
  sequence of write outcomes. The parallel schedules and the passage from a
  procedure to these counts are in the paper.
- [Drawing](ReasonAlgorithm/Drawing.lean) realizes the inputs in §6 under the
  space laws. `favors_iff` detects a positive coordinate. `Question.affine`
  expands the squared gap for a general permissible question using the space
  definition of a mark.
- [Necessity](ReasonAlgorithm/Necessity.lean) proves `invisible` and
  `necessary`. Fewer than $n$ questions leave a valid input which preserves even
  the numerical gaps but requires at least one creation.
- [Family](ReasonAlgorithm/Family.lean) connects the comparisons to the weak
  relation of the space paper. `Prefix` describes the branching up to a stop or
  the first creation. All original individuals are fixed, so Change cannot occur
  on this prefix. `prefix_lower` proves that every such tree making the correct
  choice needs at least $n$ reads on the all-tie input. `one_test` verifies the
  ordinary question used in each parallel instance. `sufficient` connects the
  answers on the geometric family to the exact read, creation and peak counts.

The paper explains the reduction to this tree. For a fixed group size the input
labels and group memberships agree in the two drawings. Before the first
creation, each branch can be unfolded along the finite run on the all-tie input.
Batch questions can be put in any consistent order. Even without a bound on the
lengths of other runs, the certificate argument in `necessary` applies to this
one finite path. The proof of the midpoint loop and the lower bound on the
number of layers are also given in the paper.

## A procedure for each function

[Direct](ReasonAlgorithm/Direct.lean) specializes the earlier translation to one
partial recursive function at a time. The numerical argument is the only varying
input to `initial`. The graph of cases can be fixed when the algorithm is
specified. The result is an expressiveness statement. It makes no claim about
the optimal cost of that translation.

## Which laws suffice for that expressiveness statement?

Here is a separate construction for §7.2. It uses a finite set of individuals,
fresh creation, ordinary three-way Similarity and preservation of earlier
decisions. Take as legal records in this weaker system those admitting an
ordering with ties of the alternatives at each subject. Permit the Observer to
specify consistent new decisions. No Collection operations or geometric
representation theorem are needed for executing the following rules.

Designate distinct A, B and E. Make E tie A and B. E denotes an empty sequence
of binary choices. For each current sequence keep a reference X, initially E. No
such reference is A or B.

To add a choice, create Y. Make Y tie X with A. Give Y a preference between B
and A according to the choice. For the remaining individuals outside the three
designated roles A, B and X, make Y favor A over each. At each old subject other
than A also make A strictly preferred to Y. Keep Y as the new reference.

Ask the current individual to compare B to A. A tie means empty. A strict answer
gives the stored choice. The previous reference is the unique alternative that
ties A there. Test every individual other than A and the subject for that tie.
Later creations cannot introduce a second answer, since each later individual
was made strictly less similar than A at that subject. Retaining an old
reference therefore preserves its sequence.

If the stock has $N$ individuals before a write, the write makes one creation
and $2(N-1)$ ordinary decisions. Recovering a previous reference on a stock of
$M$ takes $M-2$ candidate questions by exhaustive testing. Charge one additional
read to distinguish empty from the two choices. These are finite groups of
individual tests. The unique matching instance supplies the continuation. There
is no operation that reads a sequence all at once.

The ordered cases of the earlier translation compare and replace fixed prefixes
in a fixed number of positions. Use distinct fixed binary blocks for its finite
alphabet. Repeatedly read and recover the previous reference to remove a prefix.
Restore the old reference on a failed match. On success add the prescribed new
prefix in reverse order. Expanding these finite tests and constructions for the
fixed cases gives the same transition relation. This last implementation
argument is in the text. Lean checks the earlier translation and the following
facts about the individual decisions separately.

### Compatibility with space

[Individual](ReasonAlgorithm/Individual.lean) gives a consistency certificate.
Use a symmetric table of ranks, smaller meaning more similar. Take a number $m$
at least as large as all old ranks. Leave all old pairs alone. Give the new
pairs from Y to X and A rank $m+2$, the pair to B rank $m+1$ or $m+3$ according
to the choice, and every other new pair rank $m+3$. The proof checks symmetry,
the unique tie, the stored choice and the strict preference at old subjects.

Induction from the three starting individuals gives such a table for every
finite history of these decisions. `compatible` applies the space paper's
[point-order theorem](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Decisions/Ranks.lean).
The resulting injective drawing admits a full completion by the
[converse](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Representation/Drawing.lean).
This proves compatibility with the full axioms for these partial records. It
doesn't assert that every assignment allowed by the weaker system is Euclidean,
or that we can extend an arbitrary previously fixed complete geometry by the
prescribed ties.

## Description budgets

[Description.lean](ReasonAlgorithm/Description.lean) checks
[§6.7](../the_cost_of_an_algorithm.md#67-how-much-can-a-fixed-prescription-contain)
and the example in
[How to Find Bounds](../../bounds/how_to_find_bounds.md#23-bounding-the-description).
It imports only the action definitions and results.

- `listing_length`, `distinct` and `listing_count` enumerate all binary
  descriptions through a fixed length, prove there are no repetitions and count
  them. The listing convention can be any fixed decoding function. A candidate
  is a procedure correct on the whole family. An invalid listing can be excluded
  without deciding correctness during execution.
- `finite_uniform` eliminates candidates that fail at a finite size.
  `fixed_budget` proves both directions for any test. `polynomial` uses actual
  run work, requires a run on every tested input and checks every possible run.
  The input family, the cost of a run and the common constants stay fixed.
  `obstruction` gives a single cutoff that includes a failure for each candidate
  when all fail.
- `Example.endpoint` and `Example.no_polynomial` check the two explicit
  numerical profiles. They describe the quantifiers in the argument and make no
  assumption that a task has exactly these two algorithm costs.
