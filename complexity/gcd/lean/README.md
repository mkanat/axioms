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

`single_run` takes the independent tie equations in pivot form, with rank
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

- `ThreeTie` lists the possible elementary equalities among the three distances.
  `three_points`, `quarter_excluded` and `shorter` check the restriction to the
  midpoint and thirds and the one-question solution in §8.2. The argument that
  the last placement must have a tie is in the paper.
- `Cuts` describes successive bisections in integral units. `cuts_exist` and
  `prepared_answer` prove that each odd target is reached and the last left
  endpoint gives the required separation. `dyadic_minimum` derives the lower
  bound of §8.3 from the two powers supplied by
  [`prepare_bound`](../../bounds/lean/ReasonBounds.lean) for ordinary ties
  without Change. The conversion of bisections to actions is in the paper.
- `parked` checks all pair separations in §8.4 and the vacant midpoint that
  supplies the answer. The paper gives the construction and the stock argument.

The [execution check](../check_construction.py) separately tests the placements,
number of individuals, preservation of all three inputs and answer on a finite
set of examples. Run it with `python3 ../check_construction.py`.

The audit checks the transitive dependencies of declarations in `ReasonGCD`,
allowing propositional extensionality, classical choice and quotient soundness.
