# Fitting landmarks to a list of ranks

We gave the [compiler](labels.cpp) only a four-bit rank list in triangular pair
order. It had no word labels, decisions, vectors, links or corrections. We did
know how the two tests were constructed. We wanted to measure how much the
compactness of a graph description costs in random access time, and how it fares
on a list produced by a different method.

## Constructing the function

Connect each pair assigned rank one. Write $d(a,b)$ for the shortest number of
links between two vertices. Use 16 when the path needs 16 or more links or when
no path exists. Compare every predicted rank with the given integer. Store each
error as a two-byte second Entity ID and a one-byte replacement rank in the row
of the smaller ID. Use four-bit literals for the whole row when these take fewer
bytes. Every lookup consults this index first.

We tried four ways to predict a rank.

1. **Search.** Store adjacency lists and run a breadth-first search up to the
   first meeting. Search can start at one end or at both ends. With two ends,
   expand a whole layer on the side with fewer frontier vertices. This often
   avoids visiting most of the component.
2. **Pruned labels.** A
   [two-hop cover](https://web.cs.ucla.edu/~ehalperin/cozygene/publications/papers/labels.pdf)
   lets each vertex keep a list of hubs and the number of links to them.
   Minimize the sum of the two lengths over hubs in both lists, starting
   from 16. We implemented the degree-ordered
   [pruned landmark labeling](https://arxiv.org/abs/1304.4661) of Akiba, Iwata
   and Yoshida. Process hubs in decreasing degree, using smaller IDs first in
   ties. As the search from a new hub reaches a vertex, skip that vertex and its
   continuation if earlier labels already supply a route of at most that length.
   Otherwise append the hub number and length to the vertex's list. All
   comparisons in the lists use processing order as the hub number.
3. **Dense landmarks.** For the first $k$ hubs record one byte per vertex per
   hub. Take the minimum sum and maximum absolute difference of the two
   vertices' lengths over these hubs. These give upper and lower bounds on the
   capped path length. They need not bound the rank. Fit a 17 by 17 table of the
   most frequent actual rank for each combination, preferring the smaller rank
   in ties. This is an approximate predictor with exact correction.
4. **Hybrid.** Replace the first $k$ hubs of the pruned labels with columns of
   four-bit lengths for every vertex. The hub order costs two bytes per vertex.
   The lookup takes the shorter of the best path through these columns and the
   best remaining two-hop path. Distances from a hub to itself need no code. If
   one endpoint is among these hubs, read the other vertex's length to it
   directly. Otherwise all lengths used are positive. A variant adds one 64-bit
   mask to each vertex. Set bit $h \bmod 64$ for every remaining hub number $h$.
   When two masks have no bit in common we can omit the sparse intersection.

A two-hop label represents an actual route in this graph. Every shortest path of
fewer than 16 steps contains an earliest hub in the processing order. That hub
can supply the path unless an earlier hub already does. This is why the pruned
and hybrid methods predict the same graph lengths as search. Any disagreement
with the given rank still needs correction.

## Measurements

Both inputs have 6,119 Entities and 18,718,021 unordered pairs. Sizes include
every byte needed to read ranks directly from the index, including the
prediction function's data, errors, row offsets and header. There is no external
dictionary except the assignment of Entity IDs, which is common to all methods.
The inputs and reader code, construction memory, query workspace and Entity
names are excluded.

### Graph completion

On the [graph-generated list](../../algorithms/compiler/functions/), **search
from both ends for the smallest index, or use the hybrid for frequent queries.**
The graph had 11,623 edges. Graph lengths needed 16,578 corrections. The
separate 37,588-byte compressed graph file in the original study is an archive.
Here we timed reading directly from the expanded indexes.

| Index                 |     Bytes | ns per rank |     Time relative to packed |
| --------------------- | --------: | ----------: | --------------------------: |
| Packed                | 9,359,021 |       22.54 |                           1 |
| Search from one end   |   145,197 |   21,834.70 | 1,004.37 [826.21, 1,118.87] |
| Search from both ends |   145,197 |      652.29 |        29.03 [27.30, 32.24] |
| Pruned labels         | 1,115,822 |      234.54 |         10.48 [9.61, 11.41] |
| Dense 32              | 6,642,337 |       32.10 |           1.44 [1.31, 1.55] |
| Dense 128             | 4,635,216 |       92.10 |           4.17 [3.53, 4.78] |
| Dense 512             | 3,422,693 |       42.49 |           1.92 [1.75, 2.11] |
| Hybrid 64             |   824,281 |      140.01 |           6.26 [5.75, 6.88] |
| Hybrid 128            |   828,557 |       97.28 |           4.49 [4.06, 5.00] |
| Hybrid 256            | 1,051,957 |       61.87 |           2.82 [2.47, 3.02] |
| Hybrid 512            | 1,739,603 |       45.00 |           2.03 [1.86, 2.25] |
| Hybrid 256 with masks | 1,100,909 |       51.79 |           2.32 [2.17, 2.58] |
| Hybrid 512 with masks | 1,788,555 |       33.14 |           1.48 [1.34, 1.61] |

Dense 32 returned 12,079,115 entries from literal rows. Dense 128 returned
2,293,995 from those rows and had 893,335 individual exceptions elsewhere. Dense
512 returned just 13 from literal rows and had 88,326 exceptions elsewhere. This
explains why more landmarks do not always mean slower lookup. The hybrids needed
no literal rows here.

### Vector completion

On the [vector-generated list](../../algorithms/compiler/functions/semantic/),
the same procedure identified 19,100 edges. Graph lengths missed 16,261,580
ranks. Dense 32, 128 and 512 missed 15,760,446, 15,687,438 and 15,651,866. Every
search and hybrid row chose literals, so storing their prediction functions is
pointless. Reject the whole candidate when its total size exceeds the packed
list. **The packed list won this comparison** with 9,359,021 bytes and 19.96 ns
per lookup. Search would have used 9,485,911 bytes, and all the other graph
indexes were larger. This comparison covers these graph methods only.

## Verification and timing

The [graph trials](word.csv) and [vector trials](semantic.csv) ran on one
logical CPU of a Ryzen 9 9950X, with GCC 16.2.1 and AVX2. Every index was
written to a file, read back, and checked for every pair before timing. The
one-ended search checks all destinations together for each source. The other
methods check each pair separately. All timed answers were checked again outside
the timer.

Each of 32 blocks used 32,768 freshly sampled pairs of distinct IDs. One-ended
search used the first 128 of those pairs. The reader was in memory. There was
one discarded warm-up block and a new random order of methods per block. Other
CPU activity was uncontrolled. The table reports medians of per-block averages
and medians of paired ratios of averages. Intervals use the seventh and
twenty-sixth sorted ratios. Under independent blocks with a common median,
binomial tails and a union bound give at least 95% simultaneous coverage across
the 24 comparisons with packed ranks. These measure timing variation, not
uncertainty over future input lists.

The compiler uses a quadratic workspace for the all-pairs distances. Peak
resident memory across the two processes was under 225 MiB each. Larger inputs
can stream breadth-first searches by source and compute just the landmark
columns needed for each candidate. Whether the graph is useful should be tested
on a sample before paying for all the searches.

## Reproduction

Run from the axioms root after regenerating the two lists linked above. The
benchmark is specialized to the dimensions and four-bit files in those
experiments. Its binary format uses little-endian integers.

```sh
d=ai/inference/experiments/functional/landmark
out=$(mktemp -d)
g++ -O3 -march=native -std=c++20 -Wall -Wextra "$d/labels.cpp" -o "$out/labels"
for x in word semantic; do
  taskset -c 5 timeout 140s prlimit --as=1500000000 -- "$out/labels" \
    "tmp/$x-ranks/ranks.bin" "$out/$x" > "$out/$x.csv" || exit
done
```
