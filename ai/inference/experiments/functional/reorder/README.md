# Predicting ranks from similar rows

A pair of Entities can have very similar rankings of the other Entities. Use one
of those rows to predict the other. Keep the differences so that every rank,
including every tie, comes back exactly.

We started from the two frozen lists for the
[graph completion](../../algorithms/compiler/functions/) and
[vector completion](../../algorithms/compiler/functions/semantic/). Both contain
18,718,021 four-bit values for 6,119 Entities and take 9,359,021 bytes including
the header. The [program](reorder.cpp) sees only those lists. It has no access
to the words, graph or vectors. Each of the 38 trials restored the entire input
byte for byte from its compressed representation.

## Results

The [measurements](results.csv) count bytes including the original ten-byte
header, two method bytes, the permutation, any parent references and any row
statistics. Code is shared. The last three rows use an adaptive entropy code.
All earlier rows use Zstandard level 9. The ordering comparisons use 512 evenly
spaced columns unless marked as full.

| Order and prediction                      | Graph bytes | Vector bytes |
| ----------------------------------------- | ----------: | -----------: |
| Original order, direct                    |   3,054,123 |    7,409,236 |
| Nearest neighbor order, direct            |   1,690,050 |    7,159,455 |
| Tree order, direct                        |   1,838,615 |    7,480,620 |
| Tree, subtract parent row                 |     744,514 |    5,637,270 |
| Tree, use both parents                    |     893,449 |    5,196,467 |
| Original order, both parents and crossing |   2,097,725 |    5,982,970 |
| Tree, both parents and crossing           |     302,857 |    4,219,857 |
| Full tree, both parents and crossing      |     297,386 |    4,200,854 |

Reordering alone made the vector list larger in tree order. The benefit came
from using the earlier rows to predict new ones. Sampling 512 of the 6,119
columns when building the tree came within 2% of the full method on both lists.

## Deriving a function

1. Reconstruct a symmetric matrix from the list. Use values from 0 to 15,
   subtracting one from each rank. Fill the unused diagonal with zeros.
2. Compare two rows on $k$ columns. Write $d_t$ for their difference in column
   $t$. Assign cost $k\sum_t d_t^2-(\sum_t d_t)^2$. Adding a constant to an
   entire row leaves this cost unchanged.
3. Start with Entity 0. In the nearest neighbor order, append the cheapest
   unvisited neighbor of the last Entity. In the tree order, choose the cheapest
   edge from **any** visited Entity to an unvisited one. This is Prim's minimum
   spanning tree algorithm. The earlier endpoint is the parent of the new
   Entity. In the original and nearest neighbor orders the parent is simply the
   previous Entity.
4. Permute both axes together. For each row store its median difference from the
   parent over all columns. Also record how often this shift predicts the row
   exactly, using four groups separated at 50%, 80% and 99%.
5. Visit pairs $(i,j)$ in the new order with $i<j$. Write $p$ and $q$ for the
   parents of $i$ and $j$. Predict the value at $(i,j)$ using $(p,j)$ with the
   shift for $i$ and $(i,q)$ with the shift for $j$. Clamp each prediction to
   the allowed range. Favor the better accuracy group or average both, rounding
   up, when the groups match. At the root or on a diagonal reference, use the
   available prediction or zero.
6. Subtract this prediction modulo 16. Decode by adding back the same prediction
   modulo 16, then undo the permutation. All required entries have already been
   decoded. In particular, if $q<i$, symmetry gives $(i,q)$ from the earlier row
   $q$.

In the results file, orders 0 through 2 are original, nearest neighbor and tree.
Predictors 0 through 3 store the direct values, parent differences, shifted
parent differences and the two-parent differences respectively. Each stores two
values per byte before Zstandard compression.

Predictors 4 and 5 use a separate running histogram of the 16 possible
differences for each context. The context records both accuracy groups, the
combined prediction and the gap between predictions clipped to $[-3,3]$. Method
5 adds the difference between that prediction and the crossing entry $(p,q)$
adjusted by both shifts, clipped to $[-2,2]$. Boundary cases share one context.
Both sides update counts in forward order. The encoder records the probability
intervals and processes them backward with range asymmetric numeral systems
(rANS), so the decoder can read the ranks in forward order.

## Costs and prior work

At two bytes per Entity the permutation costs 12,238 bytes. The tree uses a
further 12,238 bytes for parent positions. A shift and accuracy group together
take one byte per Entity, or 6,119 more bytes. With the 12 header bytes this
totals 30,607 bytes before the compressed differences.

This is a sequential archive. To serve independent queries we can unpack it once
and use the original rank table. The prototype uses $O(n^2)$ working memory and
$O(kn^2)$ time to build the tree. Full profiles make the build cubic. It does
not establish million-Entity feasibility.

[Lemire, Kaser and Gutarra](https://arxiv.org/abs/1207.2189) studied nearest
neighbor orders for compressing tables.
[Boldi and Vigna](https://vigna.di.unimi.it/ftp/papers/p595-boldi.pdf) encoded
adjacency lists by reference to other lists.
[Duda](https://arxiv.org/abs/1311.2540) describes the entropy coding family.
Here symmetry makes references along both axes available, and we include the
cost of recovering the original IDs.

## Reproduction

Run from the repository root with GCC, Zstandard 1.6.0 and the two generated
lists at the paths below.

```sh
d=ai/inference/experiments/functional/reorder
out=$(mktemp -d)
g++ -O3 -march=native -std=c++20 -Wall -Wextra "$d/reorder.cpp" -lzstd -o "$out/reorder"
taskset -c 3 timeout 120s prlimit --as=1450000000 -- "$out/reorder" tmp/word-ranks/ranks.bin tmp/semantic-ranks/ranks.bin > "$out/results.csv"
diff "$d/results.csv" "$out/results.csv"
```
