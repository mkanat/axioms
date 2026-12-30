# Discovering rectangular regions of a rank table

A different function can apply to pairs in each of two groups and a third
function to pairs across them. If each group occupies a consecutive range of
Entity numbers, two comparisons can select among all three functions. We
searched for the boundaries and functions together.

## An exact result on an unseen list

Take the 768 Entities of [blind test](../) `u104`. Number them from zero and let
$a<b$ be the two Entity numbers. The [search](search.cpp) produced this rule for
the rank minus one.

| Pairs                  | Rule                                      | Number of pairs |
| ---------------------- | ----------------------------------------- | --------------: |
| $b<220$                | Remainder of $a+b+1$ after division by 16 |          24,090 |
| $a<220$ and $b\ge 220$ | 13                                        |         120,560 |
| $a\ge 220$             | Remainder of $b-a$ after division by 16   |         149,878 |

The 25-byte description used ten bytes for the file header, six to specify the
two tests and nine for the three functions. All 294,528 ranks came back without
corrections. The boundary of 220 was selected from the ranks. On `u111` the same
search used 515 as the boundary, dropped the 1 from the sum and used 14 between
the groups. This also took 25 bytes.

## Deriving the regions

Begin with the entire table above the diagonal. A region specifies a range of
$a$ and a range of $b$, taking only pairs with $a<b$. Within a region we
consider a cut after any row or column.

1. Sample pairs in the region. Try the 16 constants, simple bit operations, gaps
   and sums at several scales, and polynomials obtained by taking
   [differences in both directions](../../panel/#recovering-a-polynomial). For
   each of 192 sampled six-by-six squares that fit above the diagonal, derive a
   polynomial. Retain polynomials observed at least twice. For each simple
   operation choose the most frequent additive offset modulo 16 on up to 4,096
   sample pairs. Require agreement on at least a tenth of those pairs.
2. For each function count the matches in each row of the sample. Add these
   counts cumulatively. Then the count before a proposed cut is available
   immediately, and subtracting from the total gives the count after the cut.
   Repeat for columns.
3. Estimate the bits needed by the best function for each side of every cut. For
   a side with $N$ sampled pairs, $H$ hits and $E$ errors the estimate is

   $$
   H\log_2(N/H)+E\log_2(N/E)+E\log_2(15).
   $$

   Omit terms with zero count. The first two terms estimate the cost of saying
   which predictions were wrong. The last allows 15 possible alternatives to
   each wrong prediction. For a hit rate below one in sixteen use four bits per
   entry instead. Include the cost of polynomial terms in proportion to the
   sampling fraction.
4. Choose the cut with the smallest combined estimate. Require at least 96
   sample pairs on each side, and an estimated reduction of at least 48 bits and
   0.004 bits per sampled pair. Stop splitting below 1,024 pairs or at depth
   six. Repeat the search in each child, fitting new functions.
5. Write the best estimated function for the whole region with its actual
   corrections. Also try the raw ranks with and without Zstandard. Compare the
   smallest of these encodings with the actual size of the two chosen child
   encodings plus the three bytes needed to specify the cut. Keep the smaller
   description.

The sample size is sixteen times the sum of the row and column counts, limited
to the range 2,048 through 160,000. If there are fewer pairs we use all of them.
Otherwise we sample with replacement. The search runs twice, the second time
with extra operations. We retain the smaller result. A richer set of candidates
can lead the estimated costs to favor a different cut.

The search tries only one cut at each step of each run. A pair of useful cuts
can be missed if the first alone saves little. It also depends on the numbering
of the Entities. A scattered group might become a rectangle after renumbering.
This experiment keeps the supplied numbering fixed.

## Measurements

The baseline uses the same two searches for a function on the entire list and
the same choices for coding errors, without splitting. Either method can return
the original packed list unchanged. Sizes include every byte of the saved
arrays. The common reader is excluded. The reader regenerates the entire list
and checks it byte for byte against the input.

| Input                 |    Packed |  No split |  Adaptive | Regions | Bytes to specify cuts |
| --------------------- | --------: | --------: | --------: | ------: | --------------------: |
| Mixed                 | 9,359,021 |    85,892 |    39,981 |       3 |                     6 |
| Graph                 | 9,359,021 | 3,392,292 | 3,197,695 |      20 |                    57 |
| Word vectors          | 9,359,021 | 7,391,482 | 7,383,246 |      13 |                    36 |
| Various image ratings |     3,580 |     2,100 |     2,062 |       8 |                    21 |
| u104                  |   147,274 |     1,348 |        25 |       3 |                     6 |
| u111                  |   147,274 |     2,682 |        25 |       3 |                     6 |
| u112                  |   147,274 |     3,611 |     2,975 |      11 |                    30 |
| u121                  |   147,274 |    11,924 |     5,325 |       3 |                     6 |

The table lists every improvement in [the results](results.csv). Cuts helped on
four of the [17 development inputs](../../panel/) and four of the 24 blind
inputs. All other sizes tied. Across the 24 blind lists, the combined size fell
from 1,128,327 to 1,117,112 bytes. The median saving was zero. We froze the
program before running it on the blind inputs. The available operations had been
chosen with knowledge of the development examples.

On the mixed development list, the search found the split at 3,059 on both axes
and used a polynomial, a constant and a gap. The earlier
[fixed split experiment](../../panel/) used a different representation of the
corrections. It took 104,548 bytes even with advance knowledge of the boundary.
Comparing against our own 85,892-byte baseline isolates the effect of allowing
splits with the same choices of encoding. On the two original word lists, the
[specialized methods](../../) still save much more.

## Reading the results

The last CSV column describes the selected tree. For instance,
`a220(b220(5.19:5.0):5.6)` first tests whether $a<220$. If so, test whether
$b<220$. This identifies the three regions of `u104`. A split takes a one-byte
axis tag and a two-byte boundary. The text shows each leaf's encoding tag and
operation number. It omits the offsets and coefficients that the binary
description includes.

- Tag 0 stores raw packed entries and tag 1 compresses them with Zstandard
  level 3. Tag 2 compresses packed prediction errors modulo 16. Tags 3 and 4
  store each nonzero error with the number of preceding correct predictions,
  using variable-length integers, raw or Zstandard compressed. Tag 5 means the
  function is exact. Tags 1 through 4 include a four-byte payload size.
- Operation 0 is a constant and operation 1 is a polynomial. For the latter
  store one byte for the coefficient array length and two bytes per nonzero
  term, giving its exponents in the binomial basis and its coefficient. Other
  operations use a one-byte offset. Each operation number takes a byte.
- Operations 2 through 5 use exclusive OR, the number of differing bits, the
  position of the highest differing bit or the number of set bits in the gap.
  The first run also tries three series of 13 operations starting at 6, 19
  and 32. For $k=0$ through 12, take the gap divided by $2^k$, the sum of the
  two separately divided numbers, or their exclusive OR. Drop remainders on
  division. The second run adds a capped gap, differing bit counts after
  division, a divided sum and a difference of divided numbers.

## Reproduction

Prepare the [panel](../../panel/) and [blind inputs](../). From the repository
root with GCC 16.2.1 and Zstandard 1.6.0, run

```sh
d=ai/inference/experiments/functional/multiple/regions
out=$(mktemp -d)
g++ -std=c++20 -O3 -march=native -Wall -Wextra "$d/search.cpp" -lzstd -o "$out/search"
LC_ALL=C
prlimit --as=1400000000 -- "$out/search" tmp/fc-panel/*.bin tmp/word-ranks/ranks.bin tmp/semantic-ranks/ranks.bin tmp/fc-multi/blind/*.bin > "$out/results.csv"
diff "$d/results.csv" "$out/results.csv"
```

The program accepts one or more valid four-bit SR01 files with 32 through 8,192
Entities. The prototype holds the entire input and temporary arrays in memory.
