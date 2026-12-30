# Searching for formulas across different universes

The search that recovered a quartic polynomial from 18,718,021 ranks failed when
we changed the numbering of the Entities. A second method learned a number for
each Entity and recovered an equivalent polynomial. Both returned every integer
once we included the corrections.

The [effect of the Space axioms](orderings.md) limits what we can guarantee.
Even keeping every original word decision, there are enough different sets of
answers that some require almost four bits per free pair on a 16-rank scale. The
search needs to discover additional regularities in the particular data.

## Inputs

We used 17 lists in the same four-bit format.

- The original [graph and word-vector completions](../).
- Seven more completions of the same 34,691 decisions, described below.
- Six [sets of human image ratings](../observed/). Four-bit versions introduce
  ties. Separate tests of [score formulas](../distinct/) and
  [freedom to change ranks](../freedom/) use the exact ordering of the means.
- Two [sets of observations](../empirical/), votes and handwritten digits. We
  chose how to compare the observations. We did not choose their values.

Every word completion uses 6,119 Entities in the same order. For the seven new
lists, generate every pair by a rule. Then overwrite the 30,206 pairs mentioned
in the input with their earliest compatible ranks. We read back each file and
checked every original answer. In the table, the rules give the rank minus one.
Number the Entities from zero and write $a<b$. All remainders are modulo 16.

| Name      | Rule before overwriting known pairs                                                                                                  | Entries changed |
| --------- | ------------------------------------------------------------------------------------------------------------------------------------ | --------------: |
| Flat      | Always 9                                                                                                                             |          30,206 |
| Quartic   | Polynomial given below                                                                                                               |          28,545 |
| Permuted  | Same polynomial applied after randomly renumbering the Entities                                                                      |          28,574 |
| Addition  | Assign each Entity a random four-bit number. Add the two numbers and take the remainder.                                             |          28,352 |
| Hierarchy | Randomly relabel with 13-bit numbers from 0 to 6,118. Count bits from the right through the highest bit where the two labels differ. |          30,190 |
| Mixed     | Quartic in the first half, remainder of $b-a$ in the second, 15 between halves                                                       |          28,760 |
| Uniform   | Independent draws from 0 through 15 using a fixed pseudorandom seed                                                                  |          28,292 |

We chose the rules to exercise different searches. The researchers knew them.
The search programs received just the finished lists and their dimensions. These
tests measure recovery under specified conditions. They do not estimate the
prevalence of these rules in human judgments.

## Recovering a polynomial

Set $u=a(a-1)/2$ and $v=b(b-1)/2$. The quartic case uses

$$
9+7(a+b)+3(ub+va)+5uv \pmod {16}.
$$

To derive a function of this kind from ranks, the [program](newton.cpp) tries
polynomials of degree at most five in each argument. Its candidate terms are

$$
\binom{a}{i}\binom{b}{j},\qquad 0\le i,j\le 5.
$$

1. Take six consecutive rows and six consecutive columns entirely above the
   diagonal. Subtract one from each rank.
2. Take successive differences along each column, then along each row of the
   resulting coefficient table. This gives the coefficients about the sampled
   corner. For example, a first difference down and a first difference across
   give the coefficient of the product of the two offsets.
3. Translate the coefficients to the original numbering. For example, if the
   first row was $x$, expand $\binom{a-x}{i}$ as
   $\sum_{s=0}^i\binom{a}{s}\binom{-x}{i-s}$. Pascal's identity computes these
   numbers using additions and subtractions even for negative offsets. This
   avoids dividing by an even number modulo 16.
4. Try 64 such squares and the 16 constant functions. Prefer the formula that
   agrees most often with 1,024 sampled pairs, breaking ties in favor of fewer
   terms. A single altered cell can spoil a square. Sampling gives us multiple
   chances to find a clean one.
5. Evaluate the chosen formula everywhere and store each incorrect position with
   its replacement. Also try splitting the Entities in half and fitting the
   three regions separately. This tests a preselected split.

Each archive uses the original ten-byte header, one byte to distinguish the two
layouts and, per region, one byte for the term count, two per term, a four-byte
compressed length and a Zstandard stream. Each correction packs a position and
four-bit value together in four bytes before compression. The checker reads the
coefficients and corrections back and verifies every entry.
[The output](newton.csv) lists terms as two digits for $i,j$ followed by the
coefficient.

The one-region search recovered all six quartic terms. Its only errors were the
28,545 overrides. The three-region search recovered all three mixed rules,
including exactly the 28,760 necessary corrections. The same polynomial search
on permuted numbers cost more than the packed input. The
[hidden class search](../classes/) recovered the relabeled rule with 3,841 bytes
of parameters and 35,563 bytes of corrections. Its correction format also helped
on the ordinary quartic, where it took 35,711 bytes in total.

## Comparing searches

The following are measured bytes, including errors and parameters. We show costs
even when they exceed the original size. In practice keep a packed fallback. The
decoders are shared across inputs.

- **Frequencies** assigns a single distribution of ranks to the entire list.
- **IDs** takes the smallest of the [beam searches](../beam/) on the two Entity
  numbers and the list position, including a second search to explain errors.
  **Means** also makes a scaled average rank available for each Entity, at a
  cost of one byte per Entity. Its candidates include a fixed sum of means. All
  three columns use the same [coding method](beam.csv).
- **Evolution** takes the smaller [result](evolution.csv) of the five and
  31-token [evolutionary searches](../evolution/) with the default seeds.
- **Polynomial** takes the smaller of the two layouts described above.

| Input        |    Packed | Frequencies |       IDs |     Means | Evolution | Polynomial |
| ------------ | --------: | ----------: | --------: | --------: | --------: | ---------: |
| Addition     | 9,359,021 |   9,359,481 | 9,359,464 | 8,085,852 | 9,359,238 | 49,265,757 |
| Animals      |     3,580 |       3,369 |     3,278 |     2,771 |     2,861 |     13,813 |
| Automobiles  |     3,580 |       2,020 |     1,840 |     1,968 |     1,366 |      6,988 |
| Digits       | 7,894,705 |   5,246,177 | 5,239,488 | 4,601,124 | 5,245,147 | 31,685,080 |
| Flat         | 9,359,021 |      49,825 |    46,087 |    51,158 |    43,264 |    109,733 |
| Fruits       |     3,580 |       2,941 |     2,844 |     2,885 |     2,433 |     12,884 |
| Furniture    |     3,580 |       2,937 |     2,780 |     2,908 |     2,378 |     11,999 |
| Hierarchy    | 9,359,021 |   5,175,056 | 5,173,814 | 2,659,227 | 5,174,305 | 28,702,926 |
| Mixed        | 9,359,021 |   6,646,717 | 3,010,403 | 3,010,403 | 3,576,328 |    104,548 |
| Permuted     | 9,359,021 |   9,090,841 | 9,085,273 | 6,172,255 | 9,084,765 | 45,169,788 |
| Quartic      | 9,359,021 |   9,090,846 | 5,970,925 | 5,864,229 | 5,955,883 |    103,743 |
| Uniform      | 9,359,021 |   9,359,479 | 9,359,464 | 9,365,078 | 9,359,237 | 49,274,447 |
| Various      |     3,580 |       2,601 |     2,245 |     2,152 |     1,590 |     10,540 |
| Vegetables   |     3,580 |       2,898 |     2,833 |     2,925 |     2,429 |     13,342 |
| Votes        |    47,208 |      45,497 |    45,091 |    44,205 |    44,756 |    257,351 |
| Graph        | 9,359,021 |   6,275,359 | 5,428,539 | 3,203,107 | 5,415,279 | 32,184,303 |
| Word vectors | 9,359,021 |   7,904,323 | 7,734,255 | 6,510,375 | 7,755,264 | 44,136,201 |

On the original word lists, even
[randomly renumbering the Entities](../beam/permuted.csv) nearly eliminated the
gain from ID expressions over frequencies. The one-byte averages retained most
of their advantage. On the voting data, every method in this table used more
than 44,000 bytes, while recovering the hidden voting columns in the
[known family](../empirical/) took 1,400.

A low total can come from a good prediction of which ranks are more likely. The
separate error counts in the CSV files distinguish that outcome from finding a
formula that returns the actual integer without corrections.

## Reproduction

From the repository root, prepare the [two word lists](../),
[image data](../observed/) and [votes and digits](../empirical/) first. Use the
pinned word file and leave only these inputs and the seven new completions as
`.bin` files directly in `tmp/fc-panel/`. We used NumPy 2.5.5, GCC with C++20
and Zstandard 1.6.0.

```sh
d=ai/inference/experiments/functional/panel
mkdir -p tmp/fc-panel
python3 -m ai.inference.experiments.functional.panel.make ~/projects/space-ai/space/words.csv tmp/fc-panel > tmp/fc-panel/inputs.csv
diff "$d/inputs.csv" tmp/fc-panel/inputs.csv
bash "$d/run.sh"
for name in beam evolution newton; do
    diff "$d/$name.csv" "tmp/fc-panel/$name.csv"
done
```
