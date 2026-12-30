# Searching for arithmetic rules up to 17 tokens

The [search](search.cpp) recovered four short rules from synthetic lists. On the
two [word lists](../), longer formulas in the Entity numbers alone saved very
little over shorter ones. Giving the search one additional byte per Entity made
a larger difference. Both searches then found a rule that adds two rounded
averages and groups the results into at most 16 classes. Millions of ranks still
required corrections.

## Two ways to search for a formula

Write $a<b$ for the Entity numbers and $i$ for the position of the pair. The
target value is the rank minus one. We compute a four-bit result from an
expression. For each of the 16 possible results we can predict the most common
target value in that class. A formula is exact when every occupied class
contains just one target value.

1. **Beam search.** Start with the inputs and some small integers. Apply
   operations to expressions already found. For each length, keep at most 24
   expressions for building larger ones. Prefer expressions that divide the
   sample into classes where few bits are needed to specify the target. A class
   in which all targets agree needs no further information after the common
   value is known.
2. **Search for a correction rule.** Take the best expression with at most five
   tokens. Subtract its four-bit output from the target modulo 16. Search again,
   this time for a formula for the difference. Also try exclusive OR in place of
   subtraction. Combine the original formula and the correction using addition
   or exclusive OR, respectively. Keep the better combined formula.

Consider 1,024 Entities. Divide each number by 16, dropping the remainder, and
add the two quotients. If the second lowest bit of $a$ is set, invert the low
bit of the sum. Keep the low four bits. This generates the **Mixed** list.

The first search found the sum. We expected a longer expression to incorporate
the extra bit. Instead, every finalist still required corrections. The second
search recovered the extra bit as the remainder of dividing 1 by $a\bmod 4$,
where the evaluator returns zero on division by zero. This gives 0, 0, 1, 1 as
$a$ runs from 0 to 3, then repeats. Combining the two rules reproduced every
entry.

## Tests on synthetic lists

Let $P(a)$ count the bits set in $a$. All divisions below are integer divisions.
The symbol $\oplus$ means exclusive OR. The other three lists also have 1,024
Entities. The learner receives the integers in pair order and the number of
Entities. It gets no generator code.

| List    | Target, reduced modulo 16                   | Up to 5 tokens | 6 to 17 tokens | With a correction rule |
| ------- | ------------------------------------------- | -------------: | -------------: | ---------------------: |
| Shifted | $P(a/4)+P(b/4)$                             |        122,953 |         **25** |                122,955 |
| Offset  | $P(a\mathbin{\oplus}b)+(b-a)/128$           |        169,864 |         **28** |                 95,375 |
| Mixed   | $(a/16+b/16)\mathbin{\oplus}((a/2)\bmod 2)$ |         66,049 |         66,058 |                 **27** |
| Carry   | $(b-a)/64+(P(a)\bmod 4)$                    |        131,170 |         56,918 |                 **26** |

Sizes are bytes. Each [original list](results.csv) takes 261,898 bytes packed.
Bold entries required zero exceptions. The direct search found expressions of 9
and 12 tokens for Shifted and Offset. The correction search found expressions of
11 and 10 tokens for Mixed and Carry. We developed the correction search after
seeing the failure on Mixed and added Carry to test the same idea with addition.
These examples illustrate different search behaviors. They give no estimate of
how often we can recover an arbitrary hidden formula.

## Tests on the two word lists

Each list has 18,718,021 entries for 6,119 Entities and takes 9,359,021 bytes
packed. We tried the search with the same inputs as above. Then we supplied one
additional number for each Entity, obtained by averaging its ranks with all the
other Entities. We scaled the smallest average to 0, the largest to 255 and
rounded each scaled result down. The archives include all 6,119 extra bytes
whenever the expression uses those numbers.

| Inputs and method                                   |  Graph, bytes | Word vectors, bytes |
| --------------------------------------------------- | ------------: | ------------------: |
| One fixed frequency distribution for the whole file |     6,275,359 |           7,904,323 |
| Entity numbers and position, up to 5 tokens         |     5,463,884 |           7,758,379 |
| Entity numbers and position, 6 to 17 tokens         |     5,428,539 |           7,734,255 |
| Entity numbers and position, with a correction rule |     5,463,886 |           7,758,381 |
| Fixed rule, sum of scaled averages divided by 16    |     4,116,075 |           6,648,906 |
| Averages available, up to 5 tokens                  |     3,386,322 |           6,670,496 |
| Averages available, 6 to 17 tokens                  | **3,203,107** |       **6,510,375** |

The fixed rule keeps the low four bits of the quotient. The two best expressions
each use 11 tokens. Both take the high four bits of each scaled average, then
add them to obtain $s$. They assign classes as follows, keeping only the low
four bits of the result.

- **Graph.** Use $\max(1,16-\min(16,s))$. This groups all sums of at least 15
  together and keeps every smaller sum separate.
- **Word vectors.** Use $\max(1,\min(16,|s-2|))$.

Predicting the most common rank per class still misses 7,494,459 graph entries
and 14,000,099 word-vector entries. The archive codes all ranks according to
their class frequencies. The formula alone cannot answer every question.
[Using many coordinates](../ordinal/) or
[recovering the graph](../../algorithms/compiler/functions/) saved considerably
more space on the respective inputs.

### Sensitivity to Entity numbering

We [repeated the search](permuted.csv) after one random permutation of the
Entity numbers. The new table itself was the target, so no mapping back to the
original list was needed. This preserves every Entity's relationships while
changing how they are arranged in the list.

| Search with 6 to 17 tokens | Graph, bytes | Word vectors, bytes |
| -------------------------- | -----------: | ------------------: |
| Only numbers and positions |    6,267,783 |           7,904,315 |
| Averages available         |    3,194,189 |           6,512,481 |

Almost all the savings from the raw numbers disappeared relative to the single
frequency distribution. The scaled averages still helped about as much as
before.

## Search details and prior work

[Shi and colleagues](https://arxiv.org/abs/2203.10452) train a neural model to
choose how to combine programs during bottom-up synthesis.
[SyMetric](https://www.cs.utexas.edu/~isil/metric-synthesis.pdf) searches for
similar programs and repairs approximate solutions. We use conditional entropy
for ranking candidates and run a second arithmetic search on the errors.

- The search samples 1,024 pairs with replacement. For each expression, it
  counts the number $n_{cy}$ of entries with output class $c$ and target $y$.
  Let $n_c$ be the size of class $c$. The score to minimize is
  $\sum_c n_c\log_2 n_c-\sum_{c,y} n_{cy}\log_2 n_{cy}$, treating zero terms as
  zero. Terms are rounded to millionths of a bit. For the correction search we
  add one millionth of a bit per incorrect raw correction to favor direct
  matches.
- Use a separate draw of 32,768 pairs to score the retained candidates. For
  correction rules, score the combined expression on this draw. The second
  expression can have up to 11 tokens within the overall limit of 17.
- Use a 64-bit hash of all sampled 32-bit outputs to skip repeated behavior. The
  [results](results.csv) count attempted expressions before this test. Hash
  collisions, sampling and the beam limit can all discard useful rules. We
  checked every entry after decoding each reported archive.
- The five-token comparison uses the same beam and coder as the longer search.
  The [earlier expression search](../symbolic/) used different operations,
  sample size, pruning and correction costs.

The CSV gives expressions in postfix order. Each character is a token. The
inputs are `a b i n`, with `n` the Entity count. The optional `x y` give scaled
averages for `a b`. The constants `1 2 4 8 G H` mean 1, 2, 4, 8, 16 and 64. The
unary operations `p l h` count set bits, give bit length and divide by 16.
Binary `+ ^ - * m M / %` mean sum, exclusive OR, absolute difference, product,
minimum, maximum, integer division and remainder. Arithmetic uses unsigned
32-bit integers. Division and remainder by zero both return zero.

## Exact sizes

Each archive starts with eight bytes for the format, Entity count, expression
length and layout. The expression takes one byte per token. The optional scaled
averages follow it.

- The sparse layout adds eight bytes for a four-bit prediction per class and
  four bytes per exception for its position and four-bit replacement. We try
  this when its payload is shorter than 484 bytes plus one byte per entry.
- The dense layout uses
  [range asymmetric numeral systems](https://arxiv.org/abs/1402.3392). Each of
  16 classes has 15 two-byte cumulative frequency boundaries, totaling 480
  bytes. Frequencies sum to 16,384 in each class. The archive includes the
  entire encoded stream and four bytes for the final state. All ranks are
  recovered sequentially. No separate correction list is required.

The study compares shared readers and counts only data specific to a list. The
encoder builds archives in memory and the decoder checks the Entity count and
all integers. The fixed distribution uses a constant expression and the same
layouts. It differs from an [adaptive frequency model](../context/), which can
exploit changing frequencies as the list is read.

## Reproduction

After preparing the [two files](../#input-files), run from the repository root
with GCC 16.2 and libstdc++.

```sh
d=ai/inference/experiments/functional/beam
out=$(mktemp -d)
g++ -O3 -march=native -std=c++20 -Wall -Wextra "$d/search.cpp" -o "$out/search"
set -- tmp/word-ranks/ranks.bin tmp/semantic-ranks/ranks.bin
"$out/search" "$@" > "$out/results.csv"
"$out/search" --permute "$@" > "$out/permuted.csv"
diff "$d/results.csv" "$out/results.csv"
diff "$d/permuted.csv" "$out/permuted.csv"
```

Use `--files path ...` to study additional SR01 files with four-bit entries and
a 16-rank header, for 2 through 8,192 Entities. With no arguments the program
runs only the synthetic tests. Random permutations can differ across standard
libraries.
