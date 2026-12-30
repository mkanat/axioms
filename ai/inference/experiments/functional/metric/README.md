# Recovering hidden hierarchies from pair ranks

A rank list can conceal **two different hierarchies of the same Entities**. The
[search](search.cpp) recovered a function with no corrections in all 21 trials
on sums of two randomly relabeled hierarchies. It represented 8,386,560 ranks in
**12,296 bytes**. The same test rejected both [word lists](../). A separate test
bounds how many ranks a single additive tree must get wrong.

## Function and controls

Give each of 4,096 Entities a distinct six-digit base-four label, in random
order. For two labels, count the digits remaining after discarding their common
prefix. For example, 230103 and 230120 have four initial digits in common and
give 2. Call this function $U$. Take a second random assignment and call its
function $V$.

We tested three lists, using the same Entity numbers in all three.

- **Prefix** stores $U$.
- **Additive** stores $2U(i,j)+b_i+b_j$, where $b_i$ is the second label read as
  an integer modulo three. These are path lengths in a tree with an extra length
  on each leaf.
- **Sum** stores $U+V$. We also generated twenty more sums from other seeds.

We designed the search knowing these families. It receives only the ranks in
pair order. It has no access to the original labels, branching factor, number of
hierarchies or random seeds.

## Recovering two sets of labels

Let $M$ be the largest rank. In the sum controls $M=12$. Subtract each rank from
$M$ to count the initial digits shared across both assignments. Each prefix
defines a group of Entities. A pair's count is how many groups contain both
Entities.

1. Pick a pair $x,y$ whose count is 1. They share one group $G$.
2. Include in $G$ exactly $x,y$ and all Entities with positive counts with both
   $x$ and $y$.
3. Subtract 1 from the counts of all pairs inside $G$. Save the group.
4. Continue while a count of 1 remains. Reject this candidate if subtracting
   would make any count negative or if any positive count remains at the end.

To see why step 2 works, consider the two families of groups. Within a family,
two groups are disjoint or one contains the other. The single group shared by
$x,y$ must be maximal in its family. A larger group would also contain both. An
Entity outside that group would have to share groups with $x$ and $y$ in the
second family to pass step 2. Those groups would overlap, so the larger would
contain both $x$ and $y$, contradicting the count of 1. Removing a group
preserves nesting. The argument continues to apply at every step.

This is a restricted instance of
[weighted edge clique partition](https://arxiv.org/abs/2002.07761). The
procedure can stall. Two identical hierarchies produce only even counts.

To separate the groups into families, give overlapping groups that cannot be
nested different colors. Equal-sized overlapping groups also require different
colors in these regular hierarchies. Follow those constraints from group to
group, alternating between two colors. We try one coloring. For each color put
the Entities of smaller groups together, then keep those runs together when
grouping larger ones. Number the Entities in the resulting order starting at
zero. Those numbers are the candidate labels.

We try a common branching factor equal to the Entity count divided by the
largest group size. For this decoder both quantities must be powers of two, and
each level must take the same whole number of bits. The label width and
branching factor give the height. Dividing $M$ by that height gives the
candidate number of hierarchies. We accept only one or two and check every
output. The decoder needs an eight-byte header and twelve bits per Entity per
hierarchy. To evaluate one pair for a given hierarchy, take the exclusive OR of
its labels, count the bits through the highest set bit, divide by the bits per
digit and round up. Add the results across hierarchies.

This recovers labels that give the same ranks. Many assignments are equivalent,
since the children of any group can exchange positions.

## Fitting a sum of trees when the label search fails

Start with one number $h_i$ per Entity. Predict a pair by $h_i+h_j$. We tried
zero, the rank with Entity zero (self distance zero), and the least squares fit
to the pair sums. For the fit, let $s_i$ be the sum of row $i$ in the symmetric
rank table and put $S=\sum_i s_i/(2(n-1))$. Set $h_i=(s_i-S)/(n-2)$. Round to
eighths.

Using ranks with a fixed Entity corresponds to the
[Farris transform](https://epubs.siam.org/doi/abs/10.1137/0403001). On an
additive tree rooted there, the difference between the true distance and the
predicted sum is minus twice the distance from the root to the point where the
paths split.

1. Subtract the current prediction from every rank. Start with singleton groups.
   Repeatedly merge two groups that each consider the other nearest by average
   difference. We use
   [nearest-neighbor chains](https://arxiv.org/abs/1109.2378).
2. For each merge record the mean difference across its two children, rounded to
   eighths. Add this number to the prediction of every pair belonging to
   opposite children. Each pair receives exactly one adjustment in this tree.
3. To try another tree, repeat on the remaining differences. On even trees merge
   groups with the largest average difference, on odd trees the smallest. The
   fitted adjustments can have either sign. They need not describe a metric.
4. Round to the nearest integer, with ties upward, and clip to ranks 1
   through 16. Store corrections modulo 16, two per byte, with Zstandard
   level 3. Omit the correction stream entirely if every answer is right.

Each tree costs six bytes per merge for two child IDs and an adjustment. Each
nonzero starting method takes two bytes per Entity. All sizes include an
eight-byte header and exclude shared program code. Zero starts with no trees
predict rank 1 everywhere, so the corrections are exactly the packed input
values. This gives a matched general compression baseline. The
[measurements](results.csv) include every tested tree count. We decoded each
candidate from its bytes and checked all pairs.

| Input        | Packed ranks¹ | Zero, no trees | Best fitted tree archive | Exact prefix codes |
| ------------ | ------------: | -------------: | -----------------------: | -----------------: |
| Prefix       |     4,193,290 |        152,537 |                   24,578 |              6,152 |
| Additive     |     4,193,290 |        270,293 |                   32,770 |                  — |
| Sum          |     4,193,290 |      1,121,977 |                  724,869 |             12,296 |
| Graph        |     9,359,021 |      3,392,285 |                3,024,083 |                  — |
| Word vectors |     9,359,021 |      7,391,475 |                6,482,293 |                  — |

¹ Four bits per pair and the usual ten-byte header, even for the prefix control
where three bits would suffice.

The first two fitted trees reproduced all ranks exactly. On the sum, six fitted
trees still missed 463,442 pairs. On the graph list the best fitted archive used
the fixed Entity and one tree. On word vectors the least squares fit alone took
6,599,762 bytes. Adding three trees saved another 117,469 bytes. The
[other methods](../) found smaller archives on both word lists.

## Limits on distance formulas

In both word lists, the ranks of pairs $(0,1)$, $(0,4)$ and $(1,4)$ are 1, 4
and 2. Since $1+2<4$, even a sum of distances obeying the triangle inequality
cannot reproduce the ranks directly.

We can give a stronger bound for single trees with nonnegative edge lengths. For
four Entities, add the two distances for each of the three ways of partitioning
them into pairs. A tree gives equal largest sums by the
[four-point condition](https://epubs.siam.org/doi/abs/10.1137/0403001). Each
violation requires a correction to at least one of those six pairs. We tested
**3,104,165 quartets with no pair used twice** per word list. A tree must make
at least **1,721,401 errors** on the graph list and **2,502,249** on word
vectors. These bounds apply to returning the path lengths themselves. Rounding,
clipping or mapping lengths through thresholds changes the problem.

To reproduce the count, shuffle the IDs. Divide into four consecutive groups of
the largest odd size $m$ that fits. For every $x,y$ modulo $m$, select positions
$x,y,x+y,x+2y$ in the four groups, reducing each modulo $m$. Any two positions
in specified groups determine $x,y$, since 2 is invertible for odd $m$. Repeat
inside each group separately. Cross-group pairs can never recur within a group.
Discard leftovers at each division.

## Reproduction

Prepare [both rank lists](../). Run from the repository root with GCC 16.2,
libstdc++ and Zstandard 1.6.0. The random shuffles and compressed lengths can
depend on library versions. The search uses dense square arrays. These tests
cover up to 6,119 Entities.

```sh
d=ai/inference/experiments/functional/metric
out=$(mktemp -d)
g++ -std=c++20 -O3 -Wall -Wextra -pedantic "$d/search.cpp" -lzstd -o "$out/search"
prlimit --as=1100000000 -- "$out/search" tmp/word-ranks/ranks.bin tmp/semantic-ranks/ranks.bin > "$out/results.csv" 2> "$out/checks.txt"
diff "$d/results.csv" "$out/results.csv"
diff "$d/checks.txt" "$out/checks.txt"
```

The [diagnostics](checks.txt) report quartet counts and rejected attempts at
prefix recovery. Group numbers on failure count previously removed groups.
