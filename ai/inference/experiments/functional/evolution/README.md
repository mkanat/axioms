# Evolving arithmetic expressions for ranks

We looked for a formula of up to 31 tokens in the Entity numbers $a<b$ and the
pair's position $i$. Each token is a variable, a constant or one operation. The
[program](evolve.cpp) received the [two completed rank lists](../) and several
artificial examples separately. The only other input was the number of Entities.
Internally we use the stored four-bit value, which is the rank minus one.

**The search recovered some hidden formulas exactly. It found no short exact
expression for either word list.** An expression that gives the wrong integer
can still group positions that tend to have the same rank. We measured how much
space that saves by encoding the correct values separately for each group.

## Results

Each entry below is the total size in bytes, including the formula and any data
needed to correct it. The constant baseline uses the same encoder with a single
group for the entire list. Both searches use the same number of proposals. The
[earlier five-token search](../symbolic/) used different operations, search and
correction methods, so we reran the shorter limit here for comparison.

| Input               |  Constant | Up to 5 tokens | Up to 31 tokens |
| ------------------- | --------: | -------------: | --------------: |
| Graph list          | 6,274,500 |      5,526,541 |       5,415,279 |
| Word-vector list    | 7,903,841 |      7,755,264 |       7,792,859 |
| Stairs              |   261,909 |        196,708 |             181 |
| Weighted bit counts |   247,231 |        106,941 |              11 |
| Mixture             |   253,663 |        174,404 |          84,143 |
| Mixture with noise  |   253,681 |        174,616 |           5,454 |
| Cubic               |   166,903 |            130 |              15 |
| Random              |   261,907 |        262,053 |         262,080 |

The [measurements](results.csv) include the formula, the number of positions
where it is wrong and the size of the correction stream. We regenerated and
checked every entry in every result. The two word lists each take 9,359,021
bytes packed, or far less when we use [relationships between Entities](../). For
the graph list the four-token expression computes the bit length of $a^2$,
keeping the low four bits. This partitions the rows into ranges. It saves
747,959 bytes over the constant baseline, even though the expression itself is
wrong at 17,086,403 out of 18,718,021 positions. Most of the saving over packing
already comes from the encoder adapting to the frequencies of the ranks.

## Hidden formulas

Each artificial list has 523,776 entries for 1,024 Entities. All outputs are
taken modulo 16. Write $p(x)$ for the count of ones in the binary representation
of $x$.

- The cubic generator evaluated $i^3+3i+4$. The search found $(i+12)(i+3)(i+1)$.
  Expanding gives $i^3+16i^2+51i+36$, which has the same remainder for every
  integer $i$. Eleven tokens and four bytes of header suffice.
- The weighted bit counts gave the exact rule $p(a)+2p(b)$.
- The stairs generator used $\lfloor a/16\rfloor+\lfloor b/8\rfloor$. The
  19-token approximation missed only 26 entries.
- The mixture generator used $p(a\mathbin{\mathrm{XOR}}b)+\lfloor a/64\rfloor$.
  In the noisy copy, 5,274 randomly selected entries increased by one. The
  search recovered the underlying eight-token expression on that copy and missed
  it on the clean data. The scores of intermediate expressions can change which
  branches the search explores.
- The random control used independent draws from a pseudorandom generator.
  Packing the original values takes 261,898 bytes here. The encoder alone
  already costs more. Keep a literal fallback when using this search.

## Repeating the search

We repeated the experiment with [three other sets of random seeds](repeats.csv).
All four clean hidden formulas were recovered exactly at least once with the
31-token limit. Weighted bit counts succeeded in four of four runs, stairs in
three, the mixture in two and the cubic in one. The five-token runs never gave
an exact result on these inputs.

For example, one later run discovered a different formula for stairs,

$$
\left\lfloor\frac{|(a\bmod 16)-2b|+a}{16}\right\rfloor.
$$

Since $a<b$, twice $b$ is larger than the remainder of $a$ after division by 16.
The numerator is $2b$ plus the largest multiple of 16 no greater than $a$.
Dividing by 16 and rounding down gives the original rule exactly.

On the graph list the longer search saved between 104,900 and 149,820 bytes over
the matched five-token run. On the word-vector list the longer search saved
space in one run out of four. Even the best result on that list was 7,746,254
bytes, from a five-token expression. These four trials measure sensitivity to
search choices on fixed examples.

## Search procedure

[Cranmer's description of PySR](https://arxiv.org/html/2305.01582v3) explains
tournament selection, mutation and crossover for symbolic regression. Our
integer implementation uses the following procedure.

1. Draw 1,024 pairs with replacement. Initialize a population of 192 short
   random expressions. To propose a change, sample four population members and
   take the best. Replace part of its expression with part of another winner,
   change an operation or generate a new subexpression. Occasionally generate a
   fresh expression.
2. Reject duplicates and expressions over the length limit. Score the remaining
   candidates. Replace the worst of four random members if the new candidate
   scores better. Stop at 45,000 proposals, including initialization and
   rejected attempts.
3. Run four seeds for each of three scores. The first estimates the number of
   bits needed to describe the correct values given the outputs, using
   conditional entropy plus 0.02 per mismatch. The second sums the distance
   around a circle of 16 values plus one per mismatch. The third counts how many
   bits remain after the consecutive matching low bits. Every score adds 0.8 per
   token. These penalties are search heuristics.
4. Take the top twelve from each run. Choose the best by the first score on
   8,192 separately drawn pairs. Only then encode and check the entire list.
   This selection can overlook a better formula. Even though longer expressions
   include all shorter candidates in principle, these runs explore different
   subsets.

## Representation

The header stores the Entity count in two bytes, one byte for expression length
and one for whether the conditional stream follows. Each postfix token uses one
byte. Constants 0 through 15 use hexadecimal digits. S, G and H mean 16, 32
and 64. Unary p and l count one bits and bit length. Binary operations include
addition, absolute difference, multiplication, integer division, remainder, XOR
and bitwise AND. Division and remainder by zero give zero. Operations wrap to 32
bits. Take the low four bits at the end.

If any result is wrong, a binary arithmetic coder writes each target value from
its highest bit to its lowest. Separate zero and one counts start at one for
each combination of expression result and previously decoded bits of the current
value. Increment the observed count after each bit. Thus the decoder can learn
that, for instance, a formula output of 13 usually means a stored value of 4.
Decoding with this stream is sequential. Exact formulas without the stream allow
direct evaluation.

## Reproduction

From the repository root after preparing the [input files](../), with GCC 16.2.1
on x86-64 Linux, run

```sh
d=ai/inference/experiments/functional/evolution
out=$(mktemp -d)
g++ -std=c++20 -O3 -march=native -Wall -Wextra "$d/evolve.cpp" -o "$out/evolve"
"$out/evolve" tmp/word-ranks/ranks.bin tmp/semantic-ranks/ranks.bin > "$out/results.csv"
diff "$d/results.csv" "$out/results.csv"
for s in 1000 2000 3000; do
  "$out/evolve" tmp/word-ranks/ranks.bin tmp/semantic-ranks/ranks.bin "$s" |
    awk -v seed="$s" 'NR==1 {if (seed==1000)print "shift," $0; next} {print seed "," $0}'
done > "$out/repeats.csv"
diff "$d/repeats.csv" "$out/repeats.csv"
```

The optional third argument shifts the seeds for search and validation. A single
file argument runs only that list. Supply an SR01 file with 2 through 16,000
Entities, sixteen ranks and four bits per value. The implementation builds its
byte arrays in memory and excludes the shared decoder from the counts.
