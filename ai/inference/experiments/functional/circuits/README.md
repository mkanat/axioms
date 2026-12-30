# Learning a rule for combining ranks to reference Entities

On the [word-vector list](../../algorithms/compiler/functions/semantic/), an
exact minimum over references requires **at least 4,636 of the 6,119 Entities**,
even if we can choose an entirely different rule for each reference. A maximum
requires at least 3,672. Both bounds concern a particular form of the function.
Allowing corrections or changing the inputs to that function can change the
answer.

## The function

Write $r(a,b)$ for the rank of a pair and use zero for $r(a,a)$. Choose a set
$H$ of reference Entities. Keep the ranks to each reference. Compute

$$
p(a,b) = \min_{h\in H} F_h(r(a,h),r(b,h)).
$$

For instance, with $F_h(x,y)=\min(16,x+y)$ the two ranks 2 and 3 give 5. If
another reference gives 4, keep 4. The maximum variant keeps the largest answer
instead. With $F_h(x,y)=\max(1,|x-y|)$ it looks for the largest difference in
ranks to any reference.

These two examples come from familiar distance calculations.
[Landmark labeling](https://arxiv.org/abs/1304.4661) uses distances in graphs.
[Fréchet embeddings](https://kam.mff.cuni.cz/~matousek/ba-a4.pdf#page=105) use
distances to sets as coordinates. Here we use the supplied ranks directly,
without assuming they are distances. We allow **any symmetric function of two
ranks** as the operation $F_h$.

## Inferring the operation

Suppose one reference gives the inputs 2 and 3 for several pairs, whose required
ranks are 4, 5 and 7. In a minimum, its operation has to return at least 7.
Returning 6 would make it impossible to get 7, regardless of the other
references.

For each possible input to the operation, take the largest required rank among
all its occurrences. This gives the smallest permitted value in every cell. Take
the minimum over the references and compare the result with each required rank.
If any result is too large, increasing any cell can only maintain or increase
that error. So this tests **all possible operations** for a fixed set of
references. If all references must share one operation, combine their
occurrences before taking the largest rank. For a maximum reverse both
comparisons.

## Lower bounds for every choice of references

Consider a pair $a,b$ needing rank 4. Suppose that for every other Entity $h$ we
can find another pair with the same two inputs at $h$ but a required rank
above 4. Then the operation for $h$ cannot return 4 for $a,b$ in an exact
minimum. One of $a,b$ must itself be a reference. This holds even if the
operations can differ across references.

Find a group of $s$ Entities where every pair has this property. At most one
member can be left out. Each disjoint group contributes $s-1$ to a lower bound.
Reverse the comparison for a maximum.

| List         | Combination | Bound from disjoint pairs | Bound after merging groups |
| ------------ | ----------- | ------------------------: | -------------------------: |
| Graph        | Minimum     |                     2,578 |                      2,578 |
| Graph        | Maximum     |                       283 |                        288 |
| Word vectors | Minimum     |                     3,053 |                      4,636 |
| Word vectors | Maximum     |                     2,947 |                      3,672 |

The [program](search.cpp) first looks for disjoint pairs, then tries combining
groups of increasing size. It checks each proposed pair against every outside
reference before accepting it. If the program stops looking for a conflicting
pair at any reference without finding one, it drops the proposal. The search
limits can only weaken the [bounds](bounds.csv). They count references. The
columns themselves could still have a short description.

## Fitting a shared operation

We tried the 4, 16 and 64 Entities with the smallest sums of ranks, in ID order
for ties. The program learns the operation by taking the extremes as above. To
tolerate some errors with $k$ references, we also tried moving
$\lfloor t/(k+1)\rfloor$ entries inward from the extreme among the $t$ sorted
occurrences of each input. This second method is a heuristic. Both methods store
corrections for all incorrect predictions.

To test whether the procedure can discover an operation, we made a separate list
of 2,048 randomly numbered Entities with four references. Ranks between
references are 16. Ranks to references from other Entities are random integers
from 1 through 7. For two nonreferences, take the minimum over the four
references of 8 plus the bitwise exclusive OR of the two ranks. These choices
make the references easy to identify by their small sums. The learner sees only
the matrix. It recovered a table that produced all **2,096,128** ranks with no
corrections. It did not have to identify the exclusive OR expression.

| Method                                      | Control, bytes | Graph, bytes | Word vectors, bytes |
| ------------------------------------------- | -------------: | -----------: | ------------------: |
| Compress the integers directly              |        537,818 |    3,384,431 |           8,071,860 |
| Minimum of capped sums                      |        679,477 |    2,402,972 |           7,600,114 |
| Maximum of absolute differences, at least 1 |        652,314 |    3,277,187 |           8,068,554 |
| Learned minimum, extreme                    |          3,583 |    3,425,013 |           8,036,225 |
| Learned minimum, quantile                   |        145,500 |    2,845,192 |           7,608,903 |
| Learned maximum, extreme                    |        537,955 |    3,366,608 |           8,090,316 |
| Learned maximum, quantile                   |        539,193 |    3,104,226 |           7,713,726 |

These are the smallest totals per method in the [trials](results.csv). The
control used only four references. The fixed sum rule won on both word lists. On
the word-vector list the best learned rule came within 8,789 bytes of it. Other
[methods](../) saved considerably more on both.

The archive has eight header bytes for the number of Entities, number of
references, choice of minimum or maximum and compressed model length. We
compress the table of 289 bytes and all reference columns together. We
separately compress the corrections, one byte per pair giving the difference
modulo 16. If every prediction is right we omit the corrections. The baseline
always predicts 1 and stores no model. The same Zstandard level 6 compressor is
used throughout. Every trial decodes the archive in memory and compares every
entry with the input.

## Reproduction

From the repository root, prepare the [two lists](../#input-files) and run with
GCC 16.2.1, libstdc++ and Zstandard 1.6.0 on little-endian Linux.

```sh
d=ai/inference/experiments/functional/circuits
out=$(mktemp -d)
g++ -O3 -Wall -Wextra -std=c++20 "$d/search.cpp" -lzstd -o "$out/search"
taskset -c 10 prlimit --as=1300000000 -- "$out/search" tmp/word-ranks/ranks.bin tmp/semantic-ranks/ranks.bin > "$out/results.csv" 2> "$out/bounds.csv"
diff "$d/results.csv" "$out/results.csv"
diff "$d/bounds.csv" "$out/bounds.csv"
```
