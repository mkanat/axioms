# Simple Collection ties for grids and irregular lattice subsets

A square and a sequence of parallelograms let us describe some two-dimensional
Universes with **$2n-4$ simple answers**. Compile those answers into two
coordinates per Entity. On a synthetic irregular lattice of 1,048,576 Entities,
the coordinates took 4 MiB. Decoding the supplied instructions took 68 ms.

There are two uses with different guarantees.

- Given the actual ties below, every realization has the same shape up to
  similarity. The coordinates can answer both individual and Collection
  questions about that shape. The benchmark times individual queries.
- Given only a complete table of individual rankings, we can discover a
  candidate rectangle and check every rank. The resulting coordinates encode
  **only the individual answers**. Keep the original evidence for Collection
  inference. Many drawings can share those rankings, including drawings near a
  regular simplex. In particular, recognizing a square in the rankings cannot
  establish that the diagonals have equal length.

## Instructions and their meaning

Use the
[four simple ties for a square](../../../../../collections/decisions.md#an-example-where-the-three-prices-differ)
on A, B, C and D. Record these four Entity IDs as the first instruction. Up to
similarity their positions are $(0,0),(1,0),(0,1),(1,1)$.

Each later instruction names three existing Entities A, B, C and one new Entity
D. Give two simple ties.

1. A ties $(A,D)$ with $(B,C)$.
2. D ties $(A,D)$ with $(B,C)$.

Write M for the mark of $(B,C)$. Both AM and DM have length $AD/2$. Equality in
the triangle inequality places M at the midpoint of AD in every dimension. Thus
$D=B+C-A$. If B and C are the same Entity, use B directly in place of $(B,C)$.
Then the same ties reflect A through B. Require A to be different from B and C.
D must be new, and its computed position must be distinct.

Four ties followed by two per new Entity give $4+2(n-4)=2n-4$. This is an upper
bound for shapes admitting these instructions. The count allows every
participant to be either an Entity or a pair of distinct Entities.

To build a full rectangle, start at one corner. Extend both axes by a unit step
at a time, then construct every interior point $(x,y)$ using the origin, $(x,0)$
and $(0,y)$. The axis steps can also use any previously constructed step on that
axis. The interior can have holes. For a line alone, start with two Entities at
0 and 1 and apply the same reflection and addition instructions. For example,
$0,1,2,4,5,9$ uses $2=1+1-0$, $4=2+2-0$, $5=1+4-0$ and $9=4+5-0$. The
two-dimensional benchmark includes both kinds of unequal axis steps.

The [decoder](grid.cpp) consumes four 32-bit identifiers per instruction,
including the square. The whole sequence costs $16(n-3)$ bytes when these
instruction types are implicit. The decoded points cost $4n$ bytes when both
coordinates fit in unsigned 16-bit integers. No label dictionary is counted.
Once the coordinates have been verified, storing them directly is cheaper than
storing the instruction stream for these sizes. A question compares two sums of
squared coordinate differences, using signed 64-bit intermediate arithmetic.

## Finding a rectangle from individual answers

The experiment assumes complete, consecutive ranks per subject with ties. It
tries an axis-aligned rectangular grid of equally spaced points with both
dimensions at least three.

1. Extract each subject's nearest neighbors. A rectangular grid has exactly four
   corners of degree two. Other degrees are three and four.
2. Choose any corner and a closest other corner in graph steps. They are
   adjacent corners. Run breadth-first search from both corners.
3. If their separation is $s$, take the width to be $s+1$. A vertex at distances
   $u,v$ from those corners must have $x=(u+s-v)/2$ and $y=u-x$. Require integer
   coordinates in the rectangle, each occupied once.
4. For every subject and every input rank, require all alternatives at that rank
   to be at the same squared distance. Require those distances to increase
   strictly with the rank. Reject a mismatch.

The distances in step 3 are Manhattan distances in the nearest-neighbor graph.
Step 4 is essential. Swapping the second and third positive distance levels
globally in each test rectangle kept the entire nearest-neighbor graph and
produced a different consistent set of rankings. The check rejected both such
inputs and also rejected all-equal rankings. If this procedure fails, retain the
ordinary complete answer index. This procedure takes quadratic time to inspect
the explicit input and linear extra space. It does not discover arbitrary
irregular subsets or establish whether some other geometric encoding exists.

## Results

Each row gives medians for 32 blocks, after one warm-up. Each block used 65,536
fresh uniformly sampled ordered triples of distinct Entity IDs. The coordinates
and ranks were resident in memory. Timing includes generating answer signs from
already prepared queries and excludes file access, labels, producing synthetic
inputs and checking results. The two lookup methods ran in randomized order per
block.

| Input               | Decode instructions (ms) | Recognize from ranks (ms) | Coordinates (ns/query) | 16-bit ranks (ns/query) | Rank time / coordinate time |
| ------------------- | -----------------------: | ------------------------: | ---------------------: | ----------------------: | --------------------------: |
| 32 by 32            |                    0.033 |                      2.78 |                   1.27 |                    1.17 |        0.927 [0.922, 0.932] |
| 64 by 64            |                    0.183 |                     40.08 |                   1.33 |                    7.19 |           5.39 [5.17, 5.60] |
| 1,048,576 irregular |                    67.86 |                         — |                   5.15 |                       — |                           — |

The 32 by 32 rectangle used 4 KiB of coordinates or 2 MiB of ranks. The 64 by 64
rectangle used 16 KiB or 32 MiB. The rank baseline stores a full row per subject
including the diagonal. Different packing or query locality can change this
comparison. Ratios are medians of within-block ratios. The brackets give
simultaneous 95% binomial intervals adjusted for both comparisons. They assume
independent blocks and quantify timing variation on these fixed structures.

For the large case, each axis contained 1,448 positions with increments of one
or two, and the interior included a random subset of crossings. The IDs were
shuffled. The 1,048,573 instructions stand for 2,097,148 ties. The decoder
checked the references, coordinate widths, uniqueness and exact agreement with
the original positions. We supplied the instructions for this case. We did not
build a dense million-Entity table or test recognition at that size. Peak
process usage was about 101 MiB across all tests.

## Reproduction

Run from the axioms repository root on Linux. See the [trial data](results.csv)
and [summary script](report.py).

```sh
d=ai/inference/experiments/algorithms/compiler/collections/structured
out=$(mktemp -d)
g++ -std=c++20 -O3 -Wall -Wextra -march=native "$d/grid.cpp" -o "$out/grid"
flock /tmp/axioms-compiler-bench.lock taskset -c 7 timeout 80s prlimit --as=2147483648 -- "$out/grid" > "$out/results.csv"
.venv/bin/python -m ai.inference.experiments.algorithms.compiler.collections.structured.report
```

The summary reads the saved trial data. The executable writes a fresh file in
the temporary directory.
