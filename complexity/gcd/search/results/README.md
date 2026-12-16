# GCD solver run record

[The catalog](catalog.csv) lists each saved algorithm and its replayed costs.
Every tree is a complete prescription with the Euclidean handoff on unscored
branches. The recorded maxima cover the scored inputs for that tree's N. The
last three columns give an actual path attaining W. They need not equal the
three separate maxima.

Run these commands in [the search directory](../README.md).

```sh
./build/gcd-search 5 --load results/n5-r3.tree --run 12 48
./build/gcd-search 12 --load results/n12-line.tree --quiet --run 20 28
bash catalog.sh > build/replay.csv
cmp results/catalog.csv build/replay.csv
```

For larger cutoffs see the
[comparison of sixteen procedures](../../papers/trends.md),
[separate maxima and sums](trends/totals.csv), [extreme runs](trends/paths.csv)
and [dyadic replay manifest](dyadics.csv). Those comparisons measure named
algorithms. The following table concerns the small-cutoff search.

## What the runs establish

|     N | Best recorded W | Status                                                          |
| ----: | --------------: | --------------------------------------------------------------- |
|     2 |               1 | Minimum                                                         |
|     3 |               2 | Minimum                                                         |
|     4 |               5 | Minimum                                                         |
|     5 |               7 | Minimum using the [six-operation argument](../../papers/six.md) |
|     6 |               8 | Minimum with one creation. Unrestricted bounds are 7 to 8.      |
|   7–8 |              11 | Verified upper bound                                            |
|  9–10 |              13 | Verified upper bound                                            |
| 11–12 |              14 | Verified upper bound                                            |
| 13–14 |              15 | Verified upper bound                                            |
|    15 |              16 | Verified upper bound                                            |
|    16 |              17 | Verified upper bound                                            |
| 17–18 |              19 | Verified upper bound                                            |
|    19 |              25 | Verified upper bound                                            |

The paired comparisons save a read at 4, 5 and 6. At 5 the first three-read
version used three creations. Reusing the intermediate reflection as the
off-axis test point brought this down to two. At 6 the one-creation prescription
improved work from 10 to 8. At 12 the search with two reusable helpers improved
work from 29 to 14. The earlier trees are retained for comparison. A smaller
upper bound does not settle the task minimum.

## Minimum creations

With the elementary questions the exact creation minimum is zero at 2–3, one at
4–6 and two for every N ≥ 7. The
[argument at a seventh](../README.md#where-the-creation-minimum-changes)
excludes a single helper even with unlimited Changes. This resolves the
one-creation searches from seven onward independently of their timeouts. The
work minimum with two helpers remains a separate question.

The [mediant construction](../../papers/two_helpers.md) establishes the upper
bound for every cutoff. The [second manifest](mediants.csv) records the replayed
costs and tree hashes for 15 sampled cutoffs through 32. The compact program in
[two.hpp](../two.hpp) reproduces those trees. At N = 32 the two-helper
prescription uses 31 reads and 4,220 imposed decisions for 4,253 work. The
earlier restricted constructor takes 89 work with four helpers. Neither figure
is a minimum-work claim.

## Bisection and larger cutoffs

The [bisection manifest](bisections.csv) records both stock choices through 128
at sampled cutoffs. [Reverse search](../../papers/reverse.md) gives
[extremal runs](reverse.csv) at powers of two through 2^128. For example, at
2^64 the five-helper procedure takes at most 443 work, versus 480 for four.
These are exact maxima for the specified procedures.

## Run history

The one-hour campaign started on 2026-12-16 at 01:56:09 UTC, with a deadline of
02:56:09 UTC. It used the native C++20 build, OpenMP and Z3 4.16.0. It began
before the later improvements to the short-work proof and the constructors. Its
original binary was kept unchanged. The run used 14 workers for unrestricted
total work, six for individual limits and four for larger cutoffs. The working
directory is build/hour. The events file records job starts, completions and
interruptions. Each completed subproblem has a result file and each positive
answer has a saved tree. Incomplete searches can also have exclusions at smaller
budgets in their logs.

The initial build established minimum work through N = 4. At N = 5 it excluded
work six with one creation and verified the seven-work tree. It also excluded
fewer than four reads with two imposed decisions, one creation and at most seven
work. The two-read search at N = 4 excluded work five and timed out at work six.
The later paired prescription gives an upper bound of eleven for that request.

During the same window the [one-helper game](../single.hpp) resolved the
one-creation questions at 5 and 6, including the four-read minimum at work seven
and eight respectively. A separate four-worker run in build/refined tested seven
work with unrestricted placements at 6. The six-operation argument for N = 5 is
separate from the original enumeration. The proof boundaries are described in
the search notes. The line search recorded a verified plan through 19. Its
initial attempt at 20 found no plan within that constructor's limits. Higher
cutoffs can also hit its state limit. These outcomes give no general lower
bound.

### Outcome of the hour

[All 40 requests](hour.tsv) give the job settings, outcome, last tested budget
in W,R,F,C order and saved witness where applicable. The 36 initial requests
used the frozen build. Four additional requests used the later one-helper game
and six-operation argument during the same window. The time limit expired at
02:56:09 UTC. The outer guard closed the last two processes three seconds later.
In all, 19 requests established optima under their stated limits, eight
constructed upper bounds, and 13 remained unresolved in their respective runs.
These counts include different budgets on the same cutoff.

In particular the original unrestricted search at N = 5 was stopped at W = 6.
The later proof supplies the lower bound. The minimum-read attempt at N = 5
under W = 7 without a creation limit did not settle the first positive read
budget. The unrestricted N = 6 search did not resolve W = 7. The separate search
with at most three decisions also timed out. Every one-creation request at N ≥ 7
is now excluded by the seventh argument. No timeout contributed a lower bound.
