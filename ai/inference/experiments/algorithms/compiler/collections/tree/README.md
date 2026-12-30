# Simple Collection decisions and cluster trees

Suppose the only inputs are individual decisions. Every individual answer is
forced, and in every triangle the two longest sides tie. Then the
[ultrametric construction](../../../../../collections/support/ultrametric.md)
recovers a tree of clusters. This case occurs inside the [word data](../words/).
We consider the entire record to be such a tree here. Connections outside a
subtree need separate treatment.

**Storing the tree can save much more space than reducing the number of
decisions.** It also preserves which disjoint distances are incomparable. The
timing experiment starts with the tree. It does not infer that tree from a
million-Entity input.

## An optimal description with simple Collections for binary trees

For a tree where every internal node has two children, the minimum with simple
Collections is exactly $m-c$ decisions when we only have to reproduce the
individual answers and may choose the drawing. Here $m=n(n-1)/2$ and $c$ is the
number of clusters with two leaves as their children. The ultrametric lower
bound applies even with arbitrary nesting. We can reach it using only
individuals and pairs.

Assign each distance to the smallest cluster containing both endpoints. Its
squared length is that cluster's height. The individual decisions tie all
distances assigned to the same node. At a node with two children, these are the
edges of the complete bipartite graph between them. We can connect them all
using ties between edges that share one endpoint. With $r$ internal nodes this
takes $m-r$ ties in total.

At each of the $r-c$ remaining nodes above the bottom clusters we need just one
more decision.

- With one internal child, supply a preference comparing its height with the
  parent's, using a common endpoint.
- With two internal children, choose A and C in the first child so their
  distance represents its height $x$, and B and D in the second child
  representing height $y$. Let $z$ be the parent's height. Supply the decision
  **(A,B) favors (C,D) over A**.

All four distances between the children have squared length $z$. Thus the
displacements from A to C and B to D are perpendicular. The two squared
distances in the Collection question are $(x+y)/4$ and $z/4$. Its preference
gives $x+y<z$, which implies both required inequalities. Choose positive bottom
heights and let each parent exceed the sum of its children's heights, counting
leaves as zero. These heights give a consistent ultrametric drawing.

The stronger inequality can add information. For instance, $x=y=2$ and $z=3$
give the same individual answers as $x=y=1$ and $z=3$ but the Collection
preference reverses. Use the description only to reconstruct the individual
constraints. With all inferences preserved directly the
[decision minimum](../preserve/) is $m-1$, since the tree has $r-1$ edges
between internal nodes. The savings in decision count are only $c-1$. For a
perfectly balanced tree with 1,048,576 leaves that saves 524,287 out of
549,755,289,599 decisions, less than 0.0001%.

The [small-case check](verify.py) enumerates every labeled binary tree with
three through six leaves. It verifies the Collection test on symbolic cluster
heights and checks the tree lookup rule against graph searches in both
directions between every pair of distances.

| Entities | Trees | Fewer decisions with simple Collections | Largest saving |
| -------- | ----: | --------------------------------------: | -------------: |
| 3        |     3 |                                       0 |              0 |
| 4        |    15 |                                       3 |              1 |
| 5        |   105 |                                      45 |              1 |
| 6        |   945 |                                     585 |              2 |

## Looking up comparisons without generating the decisions

Give each leaf its position in depth-first order. For each gap between adjacent
leaves store the depth of their least common ancestor. The root has depth zero.
To look up a pair, take the minimum gap depth between its endpoints. This is the
depth of the pair's own least common ancestor, since each subtree occupies a
consecutive interval.

Two distances sharing an endpoint have ancestors on one branch. The deeper one
is shorter, and equal depths force a tie. For **disjoint** pairs, also find the
minimum over the interval spanning all four leaves. If that value is smaller
than both pair depths, the two nodes lie in separate branches. All three
comparison results remain possible. Otherwise the nodes are on one branch and
the depth comparison is valid. This preserves exactly the reachability relation
required by graph-based matching.

## Tests at 1,048,576 Entities

We generated two trees with a shuffled map from Entity IDs to leaf positions. In
the balanced tree, every node splits in half. In the comb, each node splits off
one leaf and keeps the rest together until only two leaves remain. The table
gives median nanoseconds per comparison in a resident batch. The payload
includes the four-byte position per Entity. It excludes labels, compiler work,
temporary arrays and allocator overhead.

| Lookup                       |      Bytes | Balanced, individual | Balanced, disjoint | Comb, individual | Comb, disjoint |
| ---------------------------- | ---------: | -------------------: | -----------------: | ---------------: | -------------: |
| Segment tree                 | 12,582,912 |               175.71 |             262.35 |           176.42 |         261.59 |
| Blocks                       | 10,223,684 |                44.94 |              60.48 |            45.68 |          59.58 |
| Formula specific to the tree |  4,194,305 |                 8.77 |               7.06 |             7.00 |           4.75 |

The segment tree stores the minimum over every aligned power-of-two interval.
Blocks stores the gaps, groups them in 32s and precomputes minima over
power-of-two spans of whole blocks starting at every block. A query can take two
overlapping spans and scan the ends. Both methods work on irregular trees too.
The last row uses a one-byte choice of two special cases. The balanced depth is
the common binary prefix length of the two leaf positions. The comb depth is the
smaller position. The formulas require a verified tree shape.

On the balanced tree the median paired segment-to-block time ratio was 3.91
[3.75, 3.99] for individual questions and 4.32 [4.18, 4.50] for disjoint
comparisons. We timed 24 blocks of 32,768 fresh random questions per workload
after a warm-up, shuffling method order within each block. Every result was
checked against independent subtree interval containment. The intervals use
binomial tails with Bonferroni adjustment for all 12 contrasts, assuming
independent blocks. The largest process peak was 26.23 MiB. These timings
include neither opening a file nor solving arbitrary Collection questions.

## Reproduction

From the axioms root, run the [benchmark](tree.cpp) and summarize the
[saved trials](trials.csv) on Linux.

```sh
d=ai/inference/experiments/algorithms/compiler/collections/tree
out=$(mktemp -d)
g++ -O3 -march=native -std=c++20 -Wall -Wextra "$d/tree.cpp" -o "$out/tree"
taskset -c 7 timeout 90s prlimit --as=2147483648 -- "$out/tree" > "$out/trials.csv"
.venv/bin/python -m ai.inference.experiments.algorithms.compiler.collections.tree.verify
.venv/bin/python -m ai.inference.experiments.algorithms.compiler.collections.tree.analyze
```
