# Recovering Boolean polynomials from ranks

**Changing 18,602 entries raised the exact polynomial for one test from 17 terms
to 17,756,423.** The search recovered the original 17 terms from the altered
list. They took 65,877 bytes including every correction. On the two
[word lists](../), this search found only constant predictors.

## Candidates

Give each entry an address consisting of bits. A term tests whether certain bits
are all 1. If they are, combine a four-bit number with the result using
exclusive OR (XOR). This operation flips each bit marked by a 1 in the number.
Start with zero. The answer is the rank minus one. For instance, a term that
checks bits 2 and 7 and flips output bits 0 and 3 counts as one term. It has
degree two because it tests two bits. A term testing no bits is a constant.

We used five choices of address for the 18,718,021 entries.

- The position in the list, starting from zero.
- The position counting back from the end.
- Any two of the three counts $a$, $g=b-a-1$, $r=6118-b$ for Entity numbers
  $0\le a<b<6119$. They count the Entities before, between and after the pair
  and sum to 6,117. Knowing any two gives the third.

## Exact term counts

For one address, turn off any subset of its 1 bits. The result is still a valid
address since decreasing either count preserves the upper bound on their sum.
For positions the same observation follows from the upper bound on the index.

For a set $T$ of bits whose address is valid, combine the outputs at **all**
subsets of $T$ by XOR. Any term testing a bit outside $T$ never contributes. A
term testing a proper subset of $T$ contributes an even number of times and
cancels. Only the term testing exactly $T$ remains. Its four-bit coefficient is
therefore forced. A term whose address is invalid never contributes on a valid
input.

The [program](search.cpp) does this for every term at once. For each input bit,
XOR the value where that bit is off into the corresponding value where it is on.
This computes the positive polarity Reed–Muller expansion. See
[Falkowski and Rahardja](https://web.cecs.pdx.edu/~mperkows/CAPSTONES/Dual/00618038.pdf)
on transforms for XOR expansions.

| Input              |   Position |   Reversed |      $a,r$ |      $a,g$ |      $g,r$ |
| ------------------ | ---------: | ---------: | ---------: | ---------: | ---------: |
| Graph              | 17,546,635 | 17,547,199 | 17,558,040 | 17,546,769 | 17,548,396 |
| Word vectors       | 17,546,555 | 17,546,814 | 17,548,524 | 17,548,737 | 17,549,109 |
| Cubic control      | 15,398,340 | 17,552,995 |     28,653 |         17 |      4,082 |
| Cubic with changes | 17,672,925 | 17,550,280 | 14,159,531 | 17,756,423 | 13,830,740 |

These counts apply to the fully expanded XOR of products of uncomplemented bits.
They give no lower bound on the size of a factored expression, a circuit or a
function with a separate list of corrections.

## Changing the output codes

Any permutation of the sixteen four-bit labels still requires at least
**8,664,252 terms on the graph list and 16,677,704 on the word-vector list** in
each tested layout. We used two bounds and took the stronger one for each
layout.

1. For each term, record the set of ranks occurring an odd number of times among
   the subsets used in its coefficient calculation. An output bit is 1 for
   exactly eight of the sixteen labels. Its coefficient is 1 when an odd number
   of ranks in the recorded set have that bit. Try all 12,870 choices of eight
   ranks and take the smallest count. The program uses a Walsh transform of the
   set frequencies to compute the counts together. This also gives a lower bound
   of 22 on the degree of **each** bit for both word lists across the five
   layouts.
2. Group the recorded sets by their size, including sets of frequency zero. For
   any size $k$, let $c_k$ count the $k$-element subsets of the sixteen four-bit
   labels with nonzero XOR. Relabeling preserves this count. Even if we could
   choose which $c_k$ sets give nonzero coefficients independently for each $k$,
   we could do no better than take the $c_k$ least frequent sets. Sum their
   frequencies over all sizes. This bounds the number of terms even when a term
   can be shared by several output bits.

## Recovering a rule despite errors

We tried degrees one, two and three. For a proposed term at the highest degree,
leave all other bits fixed and vary the tested bits in all combinations. XOR the
resulting outputs. Under the degree limit only that term can contain all the
tested bits. Repeating the calculation with other fixed bits gives new estimates
of the same coefficient. This adapts
[Reed's majority logic method](https://langevin.univ-tln.fr/cours/code/reedstory.pdf)
to incomplete cubes and four-bit outputs.

For each coefficient use up to 257 valid votes in 4,096 attempts, beginning at
zero and sampling with replacement. Accept a strict majority, otherwise use
zero. Remove the terms found at that degree and proceed to the next lower
degree. For the constant take the most frequent sampled value. This search can
miss a compact predictor. After fitting we correct every disagreement by XOR
with the needed difference.

For the cubic control, number bits from zero. The output at bit $j$ for
$0\le j<4$ is

$$
(5)_j \oplus a_j \oplus g_{j+4} \oplus (a_{j+6}g_j)
\oplus (g_{j+8}a_{j+2}g_{j+2}).
$$

Here $(5)_j$ means bit $j$ of 5. The altered control changes the entry with
$a=g=0$ and independently samples about one more change per thousand entries.
The search receives just the list. The program checks that it recovered the same
terms for both controls in the $a,g$ layout.

| Input                 | Compressed alone, bytes | Best fitted description, bytes | Entries corrected |
| --------------------- | ----------------------: | -----------------------------: | ----------------: |
| Graph                 |               3,278,981 |                      3,279,328 |        13,195,476 |
| Word vectors          |               7,425,784 |                      7,411,340 |        15,977,386 |
| Shuffled word vectors |               7,974,050 |                      7,973,961 |        15,977,386 |
| Cubic                 |                 278,532 |                             81 |                 0 |
| Cubic with changes    |                 368,272 |                         65,877 |            18,602 |

All sizes include a 13-byte header giving the format, layout, Entity count and
number of terms. A term uses four bytes. Pack two corrections per byte in the
original order and compress them with Zstandard level 5. Omit the stream for an
exact formula. The baseline uses zero terms with the same compressor. The
program serializes each candidate in memory, decodes and checks every entry. The
compressed corrections require sequential decoding. The formula alone can be
evaluated on one pair.

## Reproduction

Use the [two fixed inputs](../#input-files) from the repository root. The
[results](results.csv) used GCC 16.2.1 and Zstandard 1.6.0 on Linux. The
single-threaded run peaked at 162,836 KiB. Different Zstandard versions may give
different byte counts.

```sh
d=ai/inference/experiments/functional/boolean
out=$(mktemp -d)
g++ -std=c++20 -O3 -Wall -Wextra "$d/search.cpp" -o "$out/search" -lzstd
taskset -c 27 prlimit --as=1258291200 -- "$out/search" tmp/word-ranks/ranks.bin tmp/semantic-ranks/ranks.bin > "$out/results.csv"
diff "$d/results.csv" "$out/results.csv"
```
