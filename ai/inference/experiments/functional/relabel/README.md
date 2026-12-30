# Discovering one hidden coordinate per Entity

A formula can be short in one numbering and difficult to find in another. The
[program](find.cpp) receives only a rank list and its size. It tries to recover
a number $x_i$ for each Entity and a common function of two numbers. It also
computes lower bounds that apply to **every** choice of the numbers for five
families of functions.

## Results on the word lists

Each [input](../#input-files) contains 18,718,021 ranks. These are
[lower bounds](bounds.csv) on how many ranks any function in the indicated
family must get wrong before corrections.

| Argument of the function                            | Allowed function |     Graph | Word vectors |
| --------------------------------------------------- | ---------------- | --------: | -----------: |
| Sum of two real numbers                             | Nondecreasing    | 3,139,703 |    6,968,659 |
| Distance on a line, arbitrary spacing               | Nondecreasing    | 1,196,152 |    3,422,772 |
| Shorter distance around a circle, arbitrary spacing | Nondecreasing    |   703,628 |    1,925,947 |
| Gap between positions in a permutation              | Any              | 1,660,436 |      957,435 |
| Shorter gap in a circular permutation               | Any              | 5,023,615 |    3,681,040 |

In the last two rows we permit a different answer for every gap. For example,
the fourth row covers every possible renumbering of the Entities followed by
looking up the absolute difference of the two numbers in a table. The two
methods of proving bounds have different strengths. The numbers are minima we
can certify, and the actual required counts may be higher. Even many errors
could have a simple description. These bounds do not measure bytes.

Here are [measured sizes](results.csv) in bytes after fitting particular
functions, storing corrections and checking every reconstructed rank.

| Prediction                                       |     Graph | Word vectors |
| ------------------------------------------------ | --------: | -----------: |
| Original packed file                             | 9,359,021 |    9,359,021 |
| Zero, so the compressor gets the original values | 3,392,285 |    7,391,475 |
| Rounded sum                                      | 3,165,349 |    6,597,292 |
| Table of gaps in the original order              | 3,419,170 |    7,534,118 |
| Table of gaps in the fitted order                | 4,724,919 |    7,471,117 |
| Table of circular gaps in the original order     | 3,415,707 |    7,521,634 |
| Table of circular gaps in the fitted order       | 4,490,242 |    7,498,322 |

The sum fit improved on the matched compressor for both lists, but
[predicting from similar rows](../reorder/) produced smaller files. Fitting a
line to the graph list reduced errors from 13,193,800 to 12,852,691 and made the
file larger. The placement and values of the errors affect compression.

## Discovering the function

Use the rank minus one throughout, so the stored values are 0 through 15. Write
$s_i$ for the sum of row $i$ excluding the diagonal and $T$ for the sum over
unordered pairs. If each entry is $x_i+x_j$, then $T=(n-1)\sum_i x_i$ and
$s_i=(n-2)x_i+\sum_j x_j$. Consequently we can try

$$
x_i=\frac{s_i-T/(n-1)}{n-2}.
$$

Round each number to a multiple of $1/128$. Add the two numbers, round to the
nearest integer with ties upward and clamp to the allowed range.

For distances, infer an ordering by a spectral method. This follows the idea of
[linear and circular seriation](https://arxiv.org/abs/1807.07122). We use the
negative rank table with a zero diagonal. Multiply two centered vectors by this
table, center them again, and make them orthogonal with unit length. Repeat 32
times. For a line, sort by the first vector. For a circle, sort by the angle of
the point the two vectors assign each Entity. These are heuristic orders.

For each gap $g$ between positions in the order, find the most frequent value
among pairs with that gap, preferring the smallest value on a tie. If the table
matches

$$
\min\left(15,\left\lfloor\frac{g-1}{w}\right\rfloor\right)
$$

for every positive gap, keep just the width $w$ inferred from the initial run of
zeros.

### Recovering a circle with a random function of the gap

For an odd number of Entities we also try a construction using two reflections.
The starting idea of refining pairs by counting their relationships with other
vertices occurs in the
[Weisfeiler–Leman algorithm](https://arxiv.org/pdf/1908.05268).
[Wu and Ponomarenko](https://arxiv.org/abs/2406.15822) study this problem of
distinguishing circulant graphs more generally.

1. Choose Entity A. For each B, count the occurrences of each ordered pair of
   values $(AC,BC)$ as C runs through all Entities. Use a separate symbol for
   self-pairs.
2. Reflection about A preserves every circular gap. Thus two Entities at the
   same gap from A must have identical counts. If every group of identical
   counts has size two except A alone, swapping the members of every pair gives
   the only possible reflection about A.
3. Repeat with another center D. In circular coordinates the reflections send
   $x$ to $2a-x$ and $2d-x$ modulo $n$. Applying them successively advances by
   $2(d-a)$.
4. If this visits all Entities before returning to the start, number the
   Entities in that order. Fit the table of circular gaps and check every pair.
   A different step around the same circle may permute the table while
   reproducing the same ranks.

The method can fail if several gaps have indistinguishable counts or if the step
visits only part of the circle. We skip it when the circular histogram bound
already rules out an exact fit.

### Tests with hidden labels

We shuffled the Entity numbers before generating the lists. The search saw
neither the labels nor the rule. The first two tests used the width formula
above. The third used the sum of the two hidden labels reduced individually
modulo 8. The fourth assigned an independent pseudorandom value to every
circular gap.

| Input                           | Entities | Original packed bytes | Recovered bytes | Errors |
| ------------------------------- | -------: | --------------------: | --------------: | -----: |
| Line, width 64                  |    1,024 |               261,898 |           2,058 |      0 |
| Circle, width 32                |    1,024 |               261,898 |           2,058 |      0 |
| Sum                             |    1,024 |               261,898 |           2,056 |      0 |
| Random function of circular gap |    1,021 |               260,365 |           2,561 |      0 |

Both the spectral and reflection methods recovered an exact circular function in
the fourth test. The 2,561 bytes include 2,042 bytes of positions, a 511-byte
table and the header. When we instead chose an independent random value for each
of 523,776 **pairs**, no method beat the packed file.

## Proving lower bounds

### Monotone functions with arbitrary spacing

Choose six Entities. For each outside Entity, take its six ranks and look at all
thresholds. For any threshold, the members of the six whose ranks are at most
the threshold must have a particular arrangement.

- For sums, they form a prefix in order of increasing coordinate.
- For a line, they form an interval in the order along the line.
- For a circle, they form an arc in circular order.

An empty set or the whole group is always allowed. Equal coordinates may be
ordered consistently in any way.

For each possible ordering of the six, try deleting subsets of the six ranks
until every threshold satisfies the condition in the remaining order. The least
number of deletions is a lower bound on the number of errors for that outside
Entity. Deleting all truly wrong entries must leave a valid pattern. Sum this
cost over the outside Entities **before** taking the minimum over orders. The
same six coordinates must work for all of them.

Repeat with disjoint groups of six. Each wrong unordered pair can contribute to
at most two groups, once for each endpoint. Divide the sum of the lower bounds
by two and round up. Repeat with a second partition and keep the larger bound.
We used a fixed shuffle and an order by row sums, ignoring any incomplete group.
The program caches costs by the relative order and ties of the six ranks.

### Arbitrary functions of equally spaced gaps

In each row count the entries of one value or set of values. In a circular
permutation these counts must all agree. On a line the counts are symmetric
about the midpoint. Moving one position along the line loses one gap and gains
one gap, so the count changes by at most one.

Sort the counts. Put $L=\lfloor(n-1)/2\rfloor$. The counts on the first half of
a valid line, including the center if present, have $L+1$ entries. Sorted, they
still differ by at most one between consecutive entries because they cannot skip
any intermediate integer. Each appears twice in the full sorted list except a
possible single center entry. Index both sorted lists from zero. Write
$k=\lfloor i/2\rfloor$. The first $k$ entries of the shorter list yield at most
$2k$ entries in the full list, so position $i$ in the full list has a count at
least as large as the count at position $k$ in the shorter one. From the other
end, position $n-1-i$ has a count at most as large as the one at $L-k$. The
difference between these two counts in the full list is therefore at most $L-2k$
for $0\le i<n/2$.

Sum the excess above this limit over disjoint pairs of sorted counts. For a
circle the limit is zero. Changing one unordered pair changes at most two row
counts by one each. Sorting preserves that upper bound on the total absolute
change. Thus divide the excess by two for a single set of values. If adding the
excesses for all individual values, divide by four because a substitution can
remove one value and add another in each of two rows. Round up. The program
keeps the larger bound from the individual values combined and the best single
threshold set.

## Files and reproduction

The in-memory archive uses an eight-byte header with a format tag, Entity count,
method and corrections flag. Each fitted method stores two bytes per Entity. A
width takes two bytes. A table uses one byte per possible gap, including an
unused zero gap. Additive coordinates use a bias of 4,096 in storage. For every
method, subtract predictions modulo 16 in original order, pack two differences
per byte and compress with Zstandard level 3. Omit the stream if all differences
are zero. The program reopens each archive from bytes and checks every value.
Shared code is excluded.

Run from the repository root with GCC 16.2, Zstandard 1.6.0 and the two
[input files](../#input-files). Floating point or shuffle implementations may
change the fitted orders. The code also checks the lower bounds against 170
small instances with known labels, both before and after adding errors.

```sh
d=ai/inference/experiments/functional/relabel
out=$(mktemp -d)
g++ -std=c++20 -O3 -Wall -Wextra -ffp-contract=off "$d/find.cpp" -o "$out/find" -lzstd
taskset -c 17 timeout 120s prlimit --as=1300000000 -- "$out/find" tmp/word-ranks/ranks.bin tmp/semantic-ranks/ranks.bin "$out/bounds.csv" > "$out/results.csv"
diff "$d/results.csv" "$out/results.csv"
diff "$d/bounds.csv" "$out/bounds.csv"
```
