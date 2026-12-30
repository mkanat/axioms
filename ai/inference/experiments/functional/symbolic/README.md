# Searching for short expressions that reproduce a rank list

**The assignment of Entity IDs can hide a short formula.** On a test with 1,024
randomly relabeled Entities, searching for a short expression in the IDs left us
with 261,898 bytes. Recovering ten bits per Entity from the same ranks gave an
exact 1,288-byte function. On both frozen word lists, neither of these searches
beat the packed list.

## The expression search

The [program](search.cpp) takes a packed list of four-bit values. Each value is
the rank minus one. The input file contains the Entity count and all unordered
pairs in lexicographic order. It supplies no names, training decisions or other
information. We want the exact value at every position.

1. Select 256 pairs using a fixed random seed. Start with the position $i$, the
   two Entity IDs $a<b$, the Entity count $n$ and a few constants.
2. Form larger expressions by applying operations to earlier expressions. Work
   in order of increasing expression size, up to five tokens. When several
   intermediate expressions have identical values on the sample, keep the first.
   At the output, keep the low four bits and again merge identical predictions.
3. Keep the eight expressions with the fewest errors on the sample, breaking
   ties by length and then byte order. Evaluate each on the **whole** list.
   Store every mismatch as an exception giving its position and correct value.
4. For the shortest encoding with explicit exceptions, check whether the errors
   start at position zero and repeat at constant intervals with a constant
   increment modulo 16. If so, try storing the rule for the errors.
5. Keep the smallest of those representations, the coordinate representation
   below when applicable, and the original packed list. Decode the best
   expression and its exceptions and check every value, even if a different
   representation won. Check every pair whenever accepting coordinates.

This is an application of
[syntax-guided synthesis](https://dspace.mit.edu/entities/publication/bf74e326-5c4c-4a29-867a-cb0bd67fcc9f)
with
[bottom-up enumeration and observational equivalence](https://people.csail.mit.edu/asolar/SynthesisCourse/old_htms/Lecture3.htm).
For prior work on searching for programs that generate integer sequences using a
learned search policy, see
[Learning Program Synthesis for Integer Sequences from Scratch](https://arxiv.org/abs/2202.11908).

A sample can hide a difference between expressions and eliminate a better
candidate. Checking all entries and storing exceptions guarantees exact
reconstruction. The search does not certify a shortest program.

## Recovering coordinates

Suppose the Entities are the $2^d$ possible strings of $d$ bits, listed in some
unknown order. Suppose the stored value $D(a,b)$ is how many bits of their
strings differ. Pick Entity 0 as the origin. Its $d$ neighbors at distance one
differ from it in exactly one bit each. Number the neighbors $u_1,\ldots,u_d$ in
any order. Give Entity $a$ a 1 in position $j$ precisely when

$$
D(a,u_j)<D(a,0).
$$

Set each self-distance to zero for this test. The resulting strings have the
original coordinates up to a common bit permutation and a common choice of which
bits to complement. Neither changes the count of differences between two
strings. For arbitrary data, try this only when $n=2^d$ and the origin has
exactly $d$ neighbors at distance one. Accept only if comparing the recovered
strings reproduces every entry. This takes $O(nd)$ work to assign the strings
followed by one check per pair. Each string fits in one machine word in the
experiment.

This test covers the full binary cube. For a more general problem of recovering
a distance-preserving embedding from a graph, see
[Eppstein, Recognizing Partial Cubes in Quadratic Time](https://arxiv.org/abs/0705.1025).

## Measurements

The [results](results.csv) count bytes including headers. All synthetic cases
use 523,776 ranks on 1,024 Entities. The two frozen lists each contain
18,718,021 ranks on 6,119 Entities.

| Input values, before adding one                                    | Packed bytes | Selected bytes | Representation                    |
| ------------------------------------------------------------------ | -----------: | -------------: | --------------------------------- |
| $(i^2+i)\bmod16$                                                   |      261,898 |             14 | Expression                        |
| Number of differing bits in $a,b$                                  |      261,898 |             13 | Expression                        |
| Same with a change every 100 positions                             |      261,898 |             18 | Expression and regular correction |
| Same with about 1% random changes                                  |      261,898 |         20,545 | Expression and 5,133 exceptions   |
| Same with shuffled IDs and no changes                              |      261,898 |          1,288 | Coordinates                       |
| $\lfloor(b-a)/64\rfloor$                                           |      261,898 |             14 | Expression                        |
| Independent pseudo-random nibbles                                  |      261,898 |        261,898 | Literal                           |
| [Graph completion](../../algorithms/compiler/functions/)           |    9,359,021 |      9,359,021 | Literal                           |
| [Vector completion](../../algorithms/compiler/functions/semantic/) |    9,359,021 |      9,359,021 | Literal                           |

Both tests with changed values add one modulo 16 at the affected positions. The
regular case has 5,238 exceptions, costing 20,965 bytes with the formula and
explicit corrections. Discovering the spacing and increment drops that to 18
bytes. This extra pass examines only the best formula with explicit patches and
could miss a shorter representation with different regular errors.

The two word lists produced 26,890 candidate evaluations each on the sample,
counting duplicates before pruning. Among the eight finalists for each, the best
expressions still missed 13,195,476 graph ranks and 15,966,102 vector ranks. The
test restricts the search language, number of finalists and exception format.
Other methods can compress these lists.

## Bytes and lookup cost

- The unchanged SR01 literal has a ten-byte header and two entries per byte,
  rounding up.
- Each SF01 formula has a four-byte magic, a four-byte Entity count and a
  one-byte expression length. Each token uses one byte in postfix order. Tokens
  include `a b i n`, constants `0 1 2 4 8 F G H` (the last three equal 15, 16
  and 64), population count `p`, bit length `l`, addition, multiplication, XOR,
  absolute difference `-`, integer division and remainder. Operations use
  unsigned 32-bit arithmetic. Division and remainder by zero yield zero. Each
  exception occupies one four-byte word, with 28 bits for the index and four
  bits for its value. Exceptions occur in position order, so a point query can
  use binary search. The experiment replays them sequentially.
- SP01 uses the same layout as SF01 with the exception array replaced by a
  four-byte stride and one-byte increment.
- The SH01 representation contains four bytes of magic, a four-byte Entity count
  and $d$ bits per Entity. A lookup reads two strings and counts the differing
  bits.

All counts exclude the shared decoder, word labels and temporary memory. The
program builds the byte strings in memory. Its input range is
$32\le n\le23{,}000$, and it expects valid input. Each synthetic case includes
its own generator. The learner receives only the resulting list.

## Reproduction

From the axioms root, after generating the two word lists linked above, run on
Linux with GCC 16.2.1.

```sh
d=ai/inference/experiments/functional/symbolic
out=$(mktemp -d)
taskset -c 1 prlimit --as=1000000000 -- g++ -O3 -Wall -Wextra -std=c++20 "$d/search.cpp" -o "$out/search"
taskset -c 1 timeout 90s prlimit --as=1000000000 -- "$out/search" tmp/word-ranks/ranks.bin tmp/semantic-ranks/ranks.bin > "$out/results.csv"
diff "$d/results.csv" "$out/results.csv"
```

Omit both input paths to run the synthetic cases alone.
