# Lean checks for The Cost of Finding the Greatest Common Divisor

[Paper](../the_cost_of_finding_the_gcd.md) · [GCD](ReasonGCD.lean) ·
[Four helpers](GCDCompact.lean) · [One-helper obstruction](GCDHelper.lean) ·
[Joint budgets](GCDCompatibility.lean) · [Search](GCDSearch.lean) ·
[Synthesis](GCDSynthesis.lean) · [Optimum](GCDOptimum.lean) ·
[Thresholds](GCDThreshold.lean) · [Audit](GCDAudit.lean)

The project imports the [bounds](../../bounds/lean/README.md) and
[representation](../../representation/lean/README.md) projects. Run the
following commands from this directory with the pinned Lean toolchain.

```sh
lake exe cache get
lake build
lake test
lake env leanchecker -v ReasonGCD
lake env leanchecker -v GCDCompact
lake env leanchecker -v GCDHelper
lake env leanchecker -v GCDCompatibility
lake env leanchecker -v GCDSearch
lake env leanchecker -v GCDSynthesis
lake env leanchecker -v GCDOptimum
lake env leanchecker -v GCDThreshold
lake env leanchecker -v GCDTree
lake env leanchecker -v GCDTreeExecution
```

## GCD by Linear Comparisons

[Paper](../gcd_by_linear_comparisons.md) · [Counting arguments](GCDTree.lean) ·
[Execution and minima](GCDTreeExecution.lean)

Both modules belong to `ReasonGCD.Tree` and are included in the build and axiom
audit above. The comparison proofs depend only on Mathlib. To replay them
separately, run the last two commands after building.

Start with `Program.run`, `Program.Legal` and `Correct`. The inputs are positive
integer pairs bounded by the chosen bit width. Each run follows the answers to
the node's binary affine tests. The two tasks use the same trees and differ in
which outputs are correct.

- `certificate` turns an arbitrary correct program into a `Plan` with its
  measured maxima and exact listing counts. This lets the counting and midpoint
  arguments apply to the evaluator.
- `theorem_one`, `theorem_two`, `space_minimum` and `joint_minimum` each exhibit
  an attained minimum and bound it from both sides. `log_space` and
  `round_space` relate the independently minimized costs.
- `construction_bounds` and `exact_listing` concern the particular interval
  trees. `repeated` gives the worst charge over all sequences of requests.
- `operand_distinction` and `independent_inputs` concern GCD itself and separate
  input descriptions. Neither requires a decision tree.
- `handoff_states` and `handoff_bits` give the exact amount of information
  needed when the first operand is unavailable by the time the second arrives.

## Why a record has to isolate a position

`Correct` expresses the output requirement at each reduced fraction. `small`
gives a direct proof of the interval property of §3.1. Take a prime denominator
sufficiently large that its reciprocal is smaller than both the width of the
interval and the desired upper bound on the output. The first multiple of this
reciprocal strictly above the left endpoint lies inside the interval, and the
fraction is reduced. `one_position` applies the connected-set lemma to this
goal.

## Arithmetic of the accelerated procedure

- `reflection` proves that the GCD is unchanged by replacing the long length by
  its reflection across an integral multiple of the short one.
- `fold_inside` and `descent` check the strict inequalities and last fold.
  `descend_ok` verifies the recursion through every scale, with a zero result
  representing the branch that returns the short segment immediately.
- `two_phases` checks the decrease using the first-test subtraction. `telescope`
  verifies the product identity behind the logarithmic work bound.

## Keeping X fixed and switching after a subtraction

[GCDCompact.lean](GCDCompact.lean) checks the arithmetic of §§6.6–6.8. The
two-tie placements use the midpoint rule checked by `force_midpoint`.

- `top_ok` locates the first doubling test that fails strictly or ties.
  `down_ok` and `phase_ok` handle the early stops as well as the folds. `run_ok`
  proves the GCD and the read, placement and work estimates for every pair of
  positive integer arms. It includes an allowance of four creations.
  `near_free`, `middle_free`, `top_sign` and `spare` check local vacancy, sign
  and role facts. The geometric invariant specifying which roles are available
  at each step is in the paper.
- `hybrid_ok` checks the switch after one on ordered arms, using the square of
  their sum to bound the costs. `power` and `alternating` give the counts for
  powers of two and successive Fibonacci arms. The argument for longer fixed
  waits is in §6.7.
- `prices` compares six linear expressions for every nonnegative creation price.
  Their coefficients are empirical totals from the executable sweep. The proof
  does not minimize over other prescriptions.

[GCDHelper.lean](GCDHelper.lean) checks §7.5. `planar` realizes the perturbed
distances at once. `fixed` and `mobile` put the edges in the required form.
`alternative` supplies a perturbation preserving every scaled comparison and
avoiding both a unit edge and an unchanged distance to the proposed endpoint.
Applying this at the last placement in an arbitrary history is the argument in
the paper.

From this directory, reproduce the table or compare the arithmetic executions to
the independently simulated geometry. Each line of the comparison gives the two
arms, then R and F for fixed X, then R and F for the switch after one. The
simulator separately counts creations and tests every target for vacancy.

```sh
python3 ../check_compact.py
python3 ../check_compact.py --run 34 21
python3 ../check_compact.py --sweep 256
python3 ../check_compact.py --traces 256 > .lake/geometry.txt
lake env lean --run CheckCompact.lean 256 > .lake/arithmetic.txt
cmp .lake/geometry.txt .lake/arithmetic.txt
```

## Trade-offs

`stock_budget` eliminates the update count in the bound for arbitrary runs of
§7.4, given the counting inequality of §7.1. For the stronger bounds on straight
runs, `single_run` takes the independent tie equations in pivot form, with rank
bounded by the number of decisions and the number of available coordinates. It
applies the [denominator proof](../../bounds/lean/ReasonBounds.lean) to bound
$n$ by both $3^{R+F}$ and $3^{1+C+U}$. Theorem `budgets` gives the work and
stock inequalities, including the stronger work bound without Change.
`joint_budgets` eliminates the update budget given the two counting inequalities
and a bound on updates by imposed decisions. `imposed_floor` checks the
corresponding single-run bound on imposed decisions. `placement_cost` checks the
work formula for six creations and two imposed ties per placement. The passage
from a geometric history to the pivot hypotheses and the counting of reduced
fractions are proved in the paper.

The arithmetic uses lengths in units of the common measure. The Observer only
uses the tests and placements in the paper. The conversion of the geometric
procedure to these arithmetic invariants, the nine-individual implementation,
the asymptotic estimates, and the application of the general counting bounds to
all algorithms are in the text.

## Constructing the input

- `ThreeTie`, `three_points` and `quarter_excluded` check the candidates left by
  a tie on the target segment. `bent_third` verifies that the squared distances
  in the two drawings of §8.2 give identical elementary answers.
  `force_midpoint` applies the space paper's
  [midpoint test](https://github.com/mkanat/reasonspace/blob/75b01592ef5a8bf2734f8ee4c1c2d96d608a293f/ReasonSpace/Consequences/Decisions/Comparisons.lean)
  in any real inner product space. The argument about the last placement of X is
  in the paper.
- `Cuts` describes successive bisections in integral units. `cuts_exist` and
  `prepared_answer` prove that each odd target is reached and the last left
  endpoint gives the required separation. `bisection_cost` counts the work.
- `Grid.step` and `Grid.persist` check the denominator invariant for one new
  position and the old ones. `dyadic_minimum` derives the $3k$ lower bound given
  this invariant at the target and two imposed ties per fresh placement. The
  paper proves why each placement that independently forces straightness
  requires these ties and supplies the linear equation. No bound on the
  dimension of permitted outcomes is assumed.
- `parked` checks all pair separations in §8.4 and the vacant midpoint that
  supplies the answer. The paper gives the construction and the stock argument.
- `construction_cap` combines the two construction bounds with a solver bound
  proportional to the least exponent covering the denominator.
  `construction_floor` gives the linear lower estimate of §8.5 from the stock
  counting inequality on the odd numerators. The choice of test set and the
  asymptotic arguments are in the paper.
- `first_cut_path` checks the doubling tests and first reflection of §8.6.
  `last_cut_test` locates the final tie after reflection. `first_cut_cost`
  verifies the totals from the pass counts given in the paper.

The [execution check](../check_construction.py) separately tests the placements,
number of individuals, preservation of all three inputs and answer on a finite
set of examples. It also checks §8.6 for exponents 2 through 128 with all
earlier bisection marks still present. Run it with
`python3 ../check_construction.py`.

## Verifying the GCD

- `check_result` proves that comparing a proposal with a correctly computed
  result accepts exactly the correct lengths. `compare_segments` uses the space
  paper's midpoint distance theorem for the disjoint pairs of §9.2.
- `left_arm` checks when AX is correct. `accept_isolated` applies the
  connected-set argument to accepting records for that proposal.
- `common_isolated` shows that on a connected set of accepted lengths for two
  unit arms the reciprocal cannot change. `common_unbounded` applies the
  [bounds project](../../bounds/lean/README.md) to rule out bounded work given
  the polynomial certificates covering all accepted lengths. The derivation of
  the certificates and the cost of managing the working roles are in the paper.

Run `python3 ../check_verification.py` to exercise the verifier on 9,216
proposals. The [check](../check_verification.py) reuses the solver's
instructions, tracks the individuals assigned to each role and compares each
verdict with the numerical GCD.

The audit checks the transitive dependencies of declarations in `ReasonGCD`,
allowing propositional extensionality, classical choice and quotient soundness.

## Preparing a representation

- `paid_representation` applies the simultaneous budget bound to the two stages
  using separate limits on Changes.
- `paid_floor` derives the base-two lower estimate of §10.2 from the counting
  inequality whenever at least $2^h$ inputs must be isolated.
- `repeated_floor` reserves one read for each of the remaining readers in §10.3
  and derives a lower bound on total work given the counting inequality for
  preparation and the first check.

The interpretation of a combined run as a solver or verifier, the construction
of the table of verdicts, the stock bound and the asymptotic comparisons are in
the paper.

The [execution check](../check_verification.py) also builds 8,192 tables for
§10.3. It releases the midpoint roles after each comparison and reuses helpers
to store the verdicts. Every table entry is read back by one comparison with the
anchors.

## Profiles on separate inputs

In `ReasonGCD.Profiles`, `Input` ranges over all ordered coprime positive pairs.
The integers are used to prove what the geometric instructions do.

- `extend` checks the successive exterior reflections. `test` proves that the
  first question ties exactly at the chosen pair. `planned`, `valid` and
  `branch` verify the subtraction traces for the prearranged and adaptive
  continuations. `totals` counts the extensions and reads on both branches.
  `example_bill` checks the triple for the 3 to 5 example.
- `First` records the cost and instructions through the first question, which
  answers stop before another read and the subsequent charges for those answers.
  `First.result` takes both worst costs over all possible answers.
  `First.domain`, `First.setup` and `First.bound` derive the set of inputs where
  one read suffices, the setup limits and a common bound on those runs. `Prefix`
  gives finite slots for the instructions and question. `Count` is §3.3 applied
  with one read and at most $b$ of each other action, hence work at most $1+2b$.
- `finite_support` and `finite_domains` give the two finiteness arguments.
  `separate` constructs arbitrarily many incompatible budgets. `cutoff_finite`
  and `grows` count minimal profiles of full triples through each cutoff.
  `finite_coordinates` reduces improvements on the one-read requirements to a
  finite set of inputs. `frontiers` combines the results for any class
  containing the constructions of §10.4 and satisfying the first-read and
  counting conditions. For the constructed family alone, `ray_result` and
  `ray_count` discharge these conditions so `constructed` applies the same
  theorem without hypotheses.
- The application to all solvers uses the geometric arguments of §3.3 and
  §§10.4–10.5 in the text. Lean does not enumerate arbitrary geometric
  procedures or establish that every full profile admits a minimal improvement.

Run `python3 ../check_construction.py` to test §10.4. For each of the 79 reduced
ratios through size 16, the check runs the corresponding solver on all 1,024
ordered pairs of lengths from 1 through 32. It checks occupancy, the protected
inputs, the output length and the counts of reads, creations and Changes.

## Read limits and costs across inputs

- `clip` keeps all three costs when a solver guarantees at most $k$ reads.
  `Records` states the bounded number of stopping records and the copying
  property proved in §10.7. `recurrent` and `stable` prove stabilization across
  all inputs at once. `cap_minimal` gives coverage and `cap_infinite` gives
  infinitude. `escape` applies stabilization to a sequence of full profiles.
  `rayRecords` and `all_caps` give an instance on the constructed family at
  every positive read limit.
- `shared` applies Mathlib's Kraft inequality to the finite set of stopping
  sequences and shares their weights among the inputs reaching them. `joint`
  proves the inequality of §10.8 given the count for each sequence.
- `common_floor` uses the denominator bound on the prefix through the first
  read. `universal_limit` and `setup_unbounded` handle arbitrary drawings given
  the bound on locally constant values per system of equations. The passage to
  the prefix and the choice of positions to keep in the drawing are proved in
  §§10.8–10.9.
- `probe_exists` constructs the midpoint instructions, `probe_reduced` checks
  their successive denominators and `probe_test` proves the tie criterion.
  `probe_budget` checks the limits on placements and helpers. The scheduling of
  the alternating helpers and the reuse of §6 on each branch are in the text.

The construction check also runs the midpoint version 20,224 times. It records
the placements of §6 on the target before testing any inputs. A tie executes
that fixed list without any further questions. Each strict answer runs §6 with
its usual reads.

## Which budgets can one solver meet?

[GCDCompatibility.lean](GCDCompatibility.lean) is included in the same axiom
audit as the earlier results.

- `passes`, `shared_answer` and `impossible` check the counterexample of §10.10
  over all choices of the first question. `classify` reduces every elementary
  read on the supplied roles to a constant or one cut. `gap` supplies witnesses
  for all four open intervals. `must_test` checks the neighboring witnesses at
  the cuts. `distant` and `place_far` give the arithmetic of the adverse
  placements when helpers are unconstrained.
- `dominates` and `attained` prove that the five rows cover the cut trees and
  are themselves realized. `exact_rows` is the two-way test. `incomparable`
  checks minimality and `all_three` gives the minimum uniform limit. The passage
  from arbitrary solvers to the cut trees is in §10.11.
- `runs` checks one instruction tree on one actual configuration at a time.
  `value` uses sets of possible configurations. For any step relation and goal,
  `value_iff` proves that the numerical inequality is equivalent to the
  existence of one tree that passes on every initial case. The quantifiers
  include all permitted outcomes of a placement. `horizon_bound` checks the
  arithmetic for the blocks of reads. `vacancy` checks the reflection test used
  by the handoff.
- `Fourth.vacant`, `Fourth.identify`, `Fourth.probe_ok` and `Fourth.sufficient`
  instantiate the construction at 1:4. The two-instruction model keeps just the
  input and whether the helper has been placed. Every allowed direction gives
  the same radius and hence the same answer.
- `uniform` applies the algorithm paper's finite listing result to executions on
  all inputs through each cutoff. It needs no global correctness assumption
  about those listings.

The paper specifies the legal geometric transitions, proves why the unrestricted
handoff works and explains how to unfold a finite prescription and discard
repeated reads. The general recurrence theorem treats the transitions as
relations. It does not implement a decision procedure for geometric feasibility.

## Counting the search

[GCDSearch.lean](GCDSearch.lean) is included in the audit. For §10.14,
`length_bound` and `unbounded_reads` check the two bounds on a history's length.
`logs` counts all short strings. `commute` and `same_block` check that permuting
a block preserves its cases and length. `keys` bounds the number of records
using one answer table per block. `calls` and `cached` transfer these counts to
sets with distinct records. The paper gives the encoding of histories and
explains why a search can share a result at a repeated key. These counts leave
the work within a call to be analyzed.

## Deciding feasibility and producing a solver

[GCDSynthesis.lean](GCDSynthesis.lean) is built, audited and checked with the
other modules.

- In §10.15, after projecting onto the input variable, `rational_test` applies
  to any Boolean decision on finitely many polynomial signs. `interval` gives
  infinitely many rational inputs around a regular solution. `isolated` proves
  finiteness and the exact remaining test on roots otherwise. `open_example` and
  `cut_example` check both cases.
- In §10.16, `key_bound` gives the explicit exponential bound on the number of
  keys. `finite_pool` collects a finite set covering all finite projections
  across a finite family of sign formulas. With adjustments held at zero,
  `same_value` proves invariance under replacing the read allowances.
  `threshold` and `minimum` identify a finite value with the least uniform
  allowance admitting a plan. `trim_run` handles arbitrary code on unreachable
  branches. `synthesize` gives a plan within the node bound.
- For §10.17, `requests` and `different` check infeasibility and the
  incompatible first questions on feasible requests in the cut model of §10.11.
  `inside`, `update` and `ordered` check the arithmetic of the word
  representation. `separate` bounds the number of samples with intervening
  excluded values by the number of connected pieces covering the samples.

These are mathematical proofs. Real quantifier elimination, rational
factorization and the real component bound are results cited in the paper. The
module does not implement those algorithms or formalize the passage from
geometric histories to their polynomial systems, the bit costs, or the full
Observer implementation.

## Determining the optimum from a cutoff

[GCDOptimum.lean](GCDOptimum.lean) is part of the build and audit.

- For §10.18, `paid` follows a plan with the actual three action counts and no
  depth parameter. `from_tree` and `into_tree` relate it to a tree in which the
  first count carries the whole price. `exact_test` and `first_success` prove
  that depth equal to the allowance suffices and the first successful test is
  the least feasible work. These results apply to any rules with positive
  instruction costs. The paper justifies positivity, the handoff and truncating
  an arbitrary correct GCD solver.
- `Small.first_two` and `Small.too_small` check the successes and lower
  thresholds in the three-cut model for cutoffs 2 and 3. The reduction of other
  possible first actions to these cases is in the paper.
- For §10.19, `combine_nonneg`, `combine_strict`, `tangent` and
  `forced_distances` check the algebra behind the three certificates. The proof
  that some certificate exists at every failure, the simultaneous compression of
  drawings and certificates, and the elimination estimates are in the text.
- For §10.20, `position` and `represented` connect the grid to the actual stack
  representation in §10.16. `grid`, `distinct` and `dense_tail` check the
  request positions and the occurrence of arbitrarily large cutoffs in each open
  subinterval. `single_label` proves isolation on a connected piece when a given
  answer occurs only up to a bounded cutoff. `grid_count` applies the bounds
  paper's counting lemma given the polynomial certificates of its Appendix B.

## Preparing for a range of cutoffs

[GCDThreshold.lean](GCDThreshold.lean) checks §10.21 and the description paper's
§6.4. For every nondecreasing natural-valued function, `correct` proves the
endpoint tree returns its value. `small` counts splits and `path` bounds the
number of reads on a padded word. `everywhere` checks the length dispatch and
fallback. `optimum` specializes these results using the monotonicity of the
least feasible work. The papers cost the scans, listing and preparation.
