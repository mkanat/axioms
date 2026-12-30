# Reachability in connected graphs with a million groups

Keep the sparse graph. For a deep component that will receive repeated queries,
try labeling its vertices in depth-first order. **One traversal settled every
question in the binary tree without searching. Two traversals in opposite orders
gave much faster lookups on some graphs with many paths to the same vertex.** A
shallow graph showed little benefit.

Each graph in this experiment has 1,048,576 groups of distances after ties have
been merged. Each can arise from the same number of individual alternatives and
one subject, with an arrow recording each preference of the subject. Every graph
is connected if we ignore arrow directions.

## What the compiler stores

The input is a graph in topological order, with a sorted list of outgoing arrows
per group. All methods have the same arrays of 32-bit list offsets, destinations
and maximum reachable group numbers, including each group's own number. They
occupy about 12 to 16 MiB in these examples. A square bit matrix would require
128 GiB.

- **Search.** Start at the lower numbered group. Ignore any branch that passes
  the target number or whose maximum lies below the target.
- **One pass.** Traverse the graph depth first. Store three numbers per group.
  Record how many groups have finished when we first visit this group. Give the
  group its own finish number when we leave it, starting at 1. Record the
  minimum finish number reachable from it, including its own. These labels cost
  another 12 MiB.
- **Two passes.** Add a second set of labels, visiting the roots in reverse
  order and reading outgoing arrows in reverse order. Both passes follow the
  original arrow direction. The two sets of labels cost 24 MiB together.
- **Ranges.** After one pass, work backward through the topological order. Store
  all reachable finish numbers including the group's own number as at most four
  disjoint intervals per row. The extra storage including labels and offsets
  ranged from 16.07 to 28 MiB.

For example, suppose 17 groups were finished on entry, this group finished at
25, and its minimum was 9. Every group numbered 18 through 25 in this traversal
is reachable. Finish numbers below 9 or above 25 are unreachable. For 9 through
17 we still need to check. Use the next set of labels or a complete interval row
if available, then search the graph if necessary. Apply the same checks during
the search.

For Ranges, a gap-free label gives a complete row immediately. Otherwise merge
the complete rows of the successors with the group's own number. Omit a row if a
successor row is missing or if the merged row exceeds the cap. The experiment
has at most two successors per group and would also skip a merge with more than
two. Omitted rows always allow a search.

## Measurements

The table gives median lookup times in **milliseconds per batch** over 24 paired
runs. Timing starts with group numbers and ends after all reachability checks,
including any search. It excludes compilation, file access, word lookup and
converting Entity pairs into group numbers.

| Graph       | Questions | Search | One pass | Two passes | Ranges |
| ----------- | --------: | -----: | -------: | ---------: | -----: |
| Chain       |        64 | 65.417 |   0.0016 |     0.0033 | 0.0019 |
| Two lanes   |        64 | 31.924 |    8.512 |     0.0072 | 0.0050 |
| Grid        |        64 | 13.054 |    0.304 |      0.307 |  0.362 |
| Ribbon      |        64 | 27.454 |    6.983 |      0.092 |  7.441 |
| Binary tree |    32,768 |  3.793 |    0.325 |      0.520 |  0.416 |
| Diamonds    |        64 | 19.995 |   0.0023 |     0.0031 | 0.0030 |
| Shallow     |    32,768 |  0.721 |    0.763 |      0.647 |  0.810 |
| Butterfly   |        64 |  0.371 |    0.495 |      0.091 |  0.597 |

The next table gives **median additional build time in milliseconds** beyond
preparing the common graph. The last column counts complete rows for Ranges.

| Graph       | One pass | Two passes | Ranges | Complete rows |
| ----------- | -------: | ---------: | -----: | ------------: |
| Chain       |     9.15 |      18.34 |  10.58 |     1,048,576 |
| Two lanes   |     8.60 |      18.08 |  15.09 |     1,048,576 |
| Grid        |    15.19 |      24.73 |  16.11 |         5,116 |
| Ribbon      |    11.90 |      28.67 |  13.14 |         5,116 |
| Binary tree |     5.44 |      11.66 |   7.60 |     1,048,576 |
| Diamonds    |     7.56 |      15.67 |  10.95 |     1,048,576 |
| Shallow     |     4.36 |       9.17 |  11.86 |     1,048,576 |
| Butterfly   |    10.75 |      22.81 |  12.53 |         5,105 |

- For a known total order, use the position in that order directly. The chain
  row shows the cost of using a general method on this input.
- For the tree, the median paired Search / One pass lookup ratio was 10.94
  [9.49, 16.34]. Including label construction for one batch reduced the ratio to
  0.70 [0.55, 0.79], favoring Search.
- For the ribbon, Search / Two passes was 281 [199, 427] for lookups and 0.96
  [0.81, 1.10] including construction. The second traversal cut the median
  number of expanded vertices per batch from 794,860 to about 3,005.
- On the butterfly graph, one pass actually slowed lookups. Search / One pass
  was 0.86 [0.56, 0.99]. Search / Two passes was 4.66 [2.85, 6.07].
- Ranges covered every row of the two lanes but fewer than 0.5% of rows in the
  grid, ribbon and butterfly. Measure coverage before keeping such a table.

The brackets give simultaneous 95% intervals for paired median ratios, using
binomial tails with a Bonferroni correction across all 96 comparisons (six
pairs, eight graphs, with and without construction). Each graph has a fixed
numbering and 24 random batches. The intervals assume independent blocks. Other
activity on the machine could correlate nearby trials. Results depend on graph
structure, numbering and query distribution. Each method runs immediately after
building its own labels. The shortest batches take only a few microseconds, so
use the expansion counts in [the recorded runs](results.csv) to check whether
they needed to search.

## Inputs and correctness

[The C++ program](reach.cpp) orders each pair of distinct endpoints from lower
to higher. It checks every answer against a separate arithmetic or ancestry
test. By default it draws two uniform endpoints.

- Chain links consecutive groups. Two lanes link consecutive even and odd groups
  separately, with a shared final sink. Cross-lane misses can require a long
  traversal.
- Grid, ribbon and butterfly use 1,024 rows and 1,024 columns in row-major
  order. Grid steps go right or down. Ribbon steps go down or down and right.
  Butterfly steps go down and optionally flip one column bit, cycling through
  bits 0 to 9. For half the butterfly queries the destination is only one to
  nine rows below the source.
- The binary tree uses heap order. Half the queries start one to six parent
  steps above their destination, stopping at the root.
- Diamonds repeatedly fork into two groups that both lead to the next fork. Half
  the queries compare the two incomparable branches.
- The shallow graph has two layers. Each vertex in the first points to its
  counterpart in the second and, if present, its next neighbor there. Half the
  queries compare counterparts.

## Reproduction

We used Linux, GCC 16.2.1 and one Ryzen 9 9950X logical CPU. Each process ran
one graph with a 3 GiB address-space limit. The largest process peak was 61,956
KiB including shared graph arrays, all temporary allocations and an 8 MiB
reusable search stack and visited array. Each process discarded one warm-up
block and shuffled the method order within each block.

Run from the repository root. Change the CPU number as needed.

```bash
set -e
d=ai/inference/experiments/algorithms/compiler/reach
out=$(mktemp -d)
run_reach_benchmark() {
  flock /tmp/axioms-compiler-bench.lock taskset -c 7 timeout 120s prlimit --as=3221225472 -- "$@"
}
run_reach_benchmark g++ -std=c++20 -O3 -march=native -Wall -Wextra "$d/reach.cpp" -o "$out/run"
for i in {0..7}; do
  run_reach_benchmark "$out/run" "$i" 24 > "$out/case$i.csv"
done
{
  head -n1 "$out/case0.csv"
  for i in {0..7}; do tail -n+2 "$out/case$i.csv"; done
} > "$out/results.csv"
.venv/bin/python -m ai.inference.experiments.algorithms.compiler.reach.analyze "$out/results.csv"
```

Omit the filename to [analyze](analyze.py) the saved results.
