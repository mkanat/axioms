# Lean checks for The Cost of Dividing a Line

[Paper](../the_cost_of_dividing_a_line.md) · [Source](ReasonPartition.lean) ·
[Audit](PartitionAudit.lean) · [Execution check](../check_partition.py)

Run these commands from this directory with the pinned Lean toolchain.

```sh
lake exe cache get
lake build
lake test
lake env leanchecker -v ReasonPartition
python3 ../check_partition.py
```

The project imports [ReasonBounds](../../bounds/lean/README.md), including the
factorization and interpolation lemmas for Collection comparisons on a line. The
new checks cover the following steps.

## Adding and comparing lengths

`right_step` and `left_step` check the updates and the disjoint ranges of the
two midpoints and sum individuals. `consecutive` proves that each new midpoint
advances when there is a positive gap between runs. `walk_sum` checks the
rightward recurrence over a list of intervals. `verify` equates its final
half-distance test with equality of the two shares.

## Necessary work and unique answers

`switch` checks the effect on a balanced assignment of moving one switch.
`cover` proves the work inequality given coverage of the switches by triples.
The argument that every switch occurs in a tie is in §4.1 of the paper. `depth`
derives the two depth inequalities from the growth limit per layer when tracing
a read backward. Section 4.3 proves why such a read must exist. `unique_split`
proves that the share of length $ab$ in §5.1 must take all of one recipient's
pieces and none of the other's, using the counts of selected pieces and whether
the exceptional piece was selected.

## Separating no inputs

`binary` proves that the first $k$ powers of two can supply each required subset
sum. `compensate` and `no_half` check the total and parity obstruction.
`Grid p l` indexes the inputs of §6.1 with $p=k-1$ and $l$ variable pieces. The
indices start at zero, so the length at index $j$ is twice the stored value plus
two. `separate` supplies a subset sum and a rational interior parameter where
the corresponding excess over half vanishes.

`Safe` says that interpolating two inputs with the same record cannot balance
any of these particular shares. `capacity` derives injectivity and counts the
required records. `forced` specializes this to the read bound, and `straight`
gives the joint bound with a slot for each placement.

The proofs that the respective histories satisfy `Safe` are in §§6.3–6.4. The
Lean file does not formalize the execution model, parallel schedule or external
decision-tree theorem. The Python check runs the placements on finite examples,
including restoration of helpers between comparisons.

## The procedure for all sizes

`cursor` reduces the test at a cut to its order relative to the current
endpoint. `adjust` checks the sum updates and the range of the temporary
midpoint. `inside`, `read_stack`, `stack_injective` and `update_stack` check the
two choices, the empty tie, uniqueness and each update of a nonempty or empty
stack as appropriate.

`advance` describes a carry on the list of choices padded with high zeros.
`increment` proves the one-unit increase, preservation of length and the
relation between flips and the change in the count of ones. `overflow`
characterizes a failed increment. `trace_exact` counts all remaining flips
through overflow. Starting at zero with $m$ choices, there are $2(2^m-1)$ flips.
These lists and natural numbers describe the proof. The geometric procedure uses
two stack marks and their helpers.

Given the final carry counts from §10.1, `counter_costs` simplifies the run
equations to the exact worst-case reads, Changes, imposed decisions and work.
`read_decision_relation` eliminates the number of increments. `scan_layers`
checks the layer count when each scan occupies one layer and every remaining
action has its own layer. The scheduling argument and the bounds for a fixed
number of workers are in §10.3 of the paper.

`extend` checks that the small-input and fallback procedures give a correct
procedure on the whole family and adds the cost of choosing between them. The
hypotheses include the correctness of the individual procedures and the cost of
this choice. The proof that the cutoff is recognizable and the tree synthesis
argument are in the paper.

Run `python3 ../check_uniform.py` to exercise the counter against exhaustive
reference answers, check its exact costs, and test the finite tree search on two
and three pieces. The search uses ordinary Python lists to test the recursion.
The cutoff check uses the resulting trees on actual geometric test drawings,
verifies the eight-helper limit and checks the transition to the 23-helper
counter when given four pieces.

## Construction, execution and verification

`report_budgets` and `decide_from_checker` verify the two conversions between
decision and independent checking of binary reports for an arbitrary budget
predicate. The report selects a fixed continuation.

`ruler_step`, `last_step` and `ruler_budget` check the arithmetic of the
construction in §13.4. `ruler_reads` applies the separation bound above with
$2^p$ variable pieces, using $9^r \leq 2^{4r}$ to give a natural-number bound.
`both_expensive` proves that some input is expensive for both jobs given the
bounds on each set of short records.

`stack_copy` checks the two reflections used to copy a proposal. `stack_bill`,
`success_bill` and `shared_bill` simplify the action counts in §14.
`affine_flag` and `flag_cases` check the affine obstruction and the two totals
of §15.3. The price of a handoff, the geometric arguments giving the hypotheses
and the asymptotic comparisons are explained in the paper.

Run `python3 ../check_stages.py` for the construction families, stack proposals,
reset and second execution, and the combined costs on the four-piece example.
