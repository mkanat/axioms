# Lean checks for The Cost of Dividing a Line

[Paper](../the_cost_of_dividing_a_line.md) · [Source](ReasonPartition.lean) ·
[Audit](PartitionAudit.lean) · [Execution check](../check_partition.py)

Run these commands from this directory with the pinned Lean toolchain.

```sh
lake exe cache get
lake build
lake test
lake env leanchecker -v PartitionHandoff
lake env leanchecker -v PartitionRatios
lake env leanchecker -v PartitionListing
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

The proofs that the respective histories satisfy `Safe` are in §§6.3–6.4.

For arbitrary placements, `OpenRuns.rational_slice` keeps one rational
coordinate fixed while finding a rational input in an open set.
`OpenRuns.one_box` and `OpenRuns.count` show that open connected sets avoiding
the rational balancing inputs need at least one member of the cover per box.
`OpenRuns.grow` checks the dimension recurrence in Appendix A. `OpenRuns.budget`
takes the resulting component bound as a hypothesis and proves the inequality in
base-two units. `OpenRuns.trade` bounds the logarithmic term by a cube of the
logarithm plus $f$ times its rounded square root, deriving the finite inequality
behind the trade-off in §6.5. The construction of the open sets, rank and
component arguments and asymptotic estimates are in the paper.

The Lean file does not formalize the execution model, parallel schedule or
external decision-tree theorem. The Python check runs the placements on finite
examples, including restoration of helpers between comparisons.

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
bounds on each set of short records. Given the same separation condition and the
construction, switch and checking bounds, `same_input_gap` proves
$p(i+v)\leq160r$ in §16.2. Here $r$ bounds the reads on the family and we apply
the inequality to the list attaining that bound.

In §13.5, `ExactBudget.paired_budget`, `pair_boundary` and `intervening` check
the paired construction and the balancing share between consecutive choices.
`ExactBudget.Run` records the per-step losses derived in the text. `potential`
and `lower` derive the two trade-offs from those losses. For §13.6,
`reflect_growth` checks the tripling bound, `digit` and `refine_interval` check
the position and interval updates, and `enough` and `select` check the precision
and the use of the minimum gap. The geometric selection of a common history,
accumulation of errors over the pieces and construction of the finite
prescription are in the paper.

`stack_copy` checks the two reflections used to copy a proposal. `stack_bill`,
`success_bill` and `shared_bill` simplify the action counts in §14.
`affine_flag` and `flag_cases` check the affine obstruction and the two totals
of §15.3. The price of a handoff, the geometric arguments giving the hypotheses
and the asymptotic comparisons are explained in the paper.

Run `python3 ../check_stages.py` for the construction families, scans and
precision steps, exact fallback, stack proposals, reset and second execution,
and the combined costs on the four-piece example.

## Repeated decisions on the same cuts

[PartitionHandoff.lean](PartitionHandoff.lean) proves the finite bounds of
[§15.4](../the_cost_of_dividing_a_line.md#154-what-is-one-retained-answer-worth-to-many-readers).
The declarations are in `ReasonPartition.Handoff`. Replay the modules separately
as shown above. The audit covers both.

- `partition` proves the answer from subset sums of actual cut differences.
  `feasible` realizes every pattern by distinct flags. `read_flags` recovers it
  by ordinary comparisons.
- `construct` supplies a sequence of fresh placements, checks vacancy and keeps
  all the old positions. `realize` uses the space paper's `converse` and
  `midpoint_test` to exhibit the two ties for each new position with the request
  flags present.
- `Run` follows a controller that can read ordinary or half-distance questions,
  create helpers and Change them. A placement must satisfy its entire list of
  imposed decisions. A controller gets the answers to reads and cannot branch on
  a chosen drawing. `replay` inducts over an actual run and constructs runs on
  the shifted inputs. It proves the bound on exceptions, including collisions
  and witnesses to Changes. No coverage assumption about the cuts is needed.
- `fresh_lower` and `untrusted` apply that result to bare cuts and to an answer
  mark subject to substitution. `independent` and `prepared` add the costs of
  arbitrary readers on one request. Their only assumptions on the builder are
  that it supplies the pair boundaries and pays at least one action for each
  distinct fresh position.
- `scan_solves` and `inspect_solves` give working controllers. `bounds` proves
  existence and both bounds on the least budgets for a builder reading the flags
  and using the fresh placements above. `hundred` instantiates both minima on
  the real line with 100 pairs and 100 readers and proves that their intervals
  are disjoint.

The lower bounds use a relaxation. `Correct` requires a completed run on each
input and correctness of every completed run. Any terminating correct procedure
meets these requirements. The two upper-bound controllers have only reads and
terminate by exhausting a finite list or after one read. The paper explains the
translation of a geometric history to the controller model and the asymptotic
comparison with construction cost.

## General binary requests

[PartitionRatios.lean](PartitionRatios.lean) checks the general construction and
reader of
[§15.5](../the_cost_of_dividing_a_line.md#155-does-the-saving-hold-for-general-partition).

- `requests` supplies physical flags for every list and `identify` proves that
  their answers determine the list in its layout. `construct_all` produces a
  sequence of realized placements for the prefixes, with the flags present, and
  bounds the total work including reads. `write_note` checks how to add the
  answer mark or use an existing individual.
- `cell` follows successive comparison answers. `bisect` checks the exterior
  midpoint and its comparison. `encloses` and `unique` show that the resulting
  interval identifies at most one ratio. `label` uses mathematical choice over a
  finite set of pairs for a fixed leaf. `certified` justifies the final test on
  the two dyadic multiples.
- `all_inputs` proves that every positive list fitting the fields reaches a
  successful vector of ratios and that its PARTITION answer is exact at any
  positive scale. `solve_layout` supplies the geometric paths for all fields of
  that list. `fast_correct` also applies outside the fields. `budget` checks the
  summed comparison and bisection budgets. `hard_layout` checks the widths
  needed to apply the earlier replay theorem.

The Lean proof treats each successful path by its comparisons. It does not
encode the full controller for the eleven helpers, the exhaustive fallback or
the minimization over layouts. The paper gives these arguments. Run
`python3 ../check_ratios.py` to exercise the placements, restorations, exact
checks and fallback, including mismatched requests.

## How many terminal reports?

[PartitionListing.lean](PartitionListing.lean) checks
[§16.5](../the_cost_of_dividing_a_line.md#165-how-much-did-we-write-down).
`minimal` proves the minimum binary width of a positive list. `History` indexes
the outcomes of the bisections. `table` assigns one bit per index using a fixed
enumeration. `entries` and `limits` count just that block. `accepted` checks the
verdict after successful exact tests, even for lengths outside the layout.
`literal` selects a narrowest reference and proves that every fitting input
reaches a correct bit via the comparison paths of §15.5.

For the two-piece example, `pair_fits`, `pair_path` and `reachable` give an
injection into successful histories. `pair_report` checks the bit and
`two_answer` proves the direct tie criterion. This counts a particular block of
a particular description. The minimum description length remains open.
