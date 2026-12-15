# Lean checks for The Cost of Finding the Greatest Common Divisor

[Paper](../the_cost_of_finding_the_gcd.md) · [Source](ReasonGCD.lean) ·
[Audit](GCDAudit.lean)

The project imports the [bounds project](../../bounds/lean/README.md). Run the
following commands from this directory with the pinned Lean toolchain.

```sh
lake exe cache get
lake build
lake test
lake env leanchecker -v ReasonGCD
```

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
  [midpoint test](../../../space/lean/ReasonSpace/ReasonSpace/DecisionsPaper.lean)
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
