# Choosing different reference rows for different parts of a rank list

On 24 [held-out inputs](../), allowing a choice of reference row reduced the
total size from **1,124,987 to 719,052 bytes**. Allowing changes of reference
_within_ a row contributed only 24 bytes of the saving after fallbacks. On a
separate control designed to require such changes, they reduced the archive from
65,505 to 22,662 bytes after fallbacks.

## A dictionary available to the reader

Let $r(i,j)$ be the rank minus one, in the range 0 through 15. Read the pairs in
order, first by $i$, then by $j$, where $i<j$. For any $k<i$, the reader already
has all $r(k,j)$ needed for the current row. Thus each earlier row supplies a
function of $j$. We can use a different function for each part of the current
row. We paid for its values when we stored the earlier row.

For example, if a stretch of row 12 reads 3, 5, 1, 2 where row 4 reads 1, 3, 15,
0, we can say to add 2 to row 4 and keep the remainder after division by 16.
These four ranks alone would take two bytes packed. Selecting the function costs
three bytes. A much longer stretch obeying the same rule still takes only three
bytes.

[Boldi and Vigna](https://vigna.di.unimi.it/ftp/papers/p595-boldi.pdf#page=3)
describe compressing graph adjacency lists by reference to earlier lists. Here
we refer to ranks at matching positions. We keep the original numbering
throughout. The [row-reordering study](../../reorder/) separately tests
permutations and predictions involving both endpoints.

## Finding the rules

The [program](dictionary.cpp) tests four variants. The one-template variants
allow row zero as a reference. The many-template variants also allow the
immediately preceding row and up to six more rows found by sampling.

1. Split the range of remaining columns into thirds. In each third containing at
   least eight columns, compare the current row with every earlier row at eight
   evenly spaced columns.
2. Add two candidates from each such third. Choose the row matching the most
   entries exactly and the row with the least variation in the differences. For
   eight differences $d_j$ the latter minimizes $8\sum_j d_j^2-(\sum_j d_j)^2$.
   Remove duplicate candidates.
3. For each candidate, try subtraction modulo 16 and bitwise exclusive OR.
   Encode the result. The reader adds the differences back modulo 16 or repeats
   the exclusive OR. Also try the values directly, without a reference.
4. In the whole-row variants keep the smallest encoding of the row. In the split
   variants, recursively divide any stretch longer than 64 entries at the
   multiple of 64 nearest its midpoint, rounding upward on ties. Each child can
   use any candidate for the row. Working from the leaves up, compare storing
   each stretch intact with storing its two best children plus one byte for the
   split. Keep the smaller.

The last step minimizes the actual number of bytes within this set of choices. A
split cannot change which earlier values the reader has, because every encoding
reproduces every integer. Sampling can miss a better reference. The single
reference is fixed at the first row. We did not search across row orders.

## Byte costs and verification

The header contains a four-byte format tag and a two-byte Entity count. Each
node uses a byte including the choice of split or encoding and space for a
four-bit default. A reference adds two bytes, including one bit to select the
operation. A leaf uses one of four encodings.

- Pack the original entries directly, two per byte.
- For one constant result use the four-bit default alone.
- For rare departures from the most frequent result, store a two-byte count and
  a list of local positions and four-bit replacements. Give each position just
  enough bits to address the stretch.
- Use a canonical Huffman code. Store the 16 code lengths in eight bytes, then
  the coded results.

Each leaf ends on a byte boundary. The program builds all four archives, checks
the predicted size against the bytes actually written for each row, decodes each
archive and compares the whole table. It also tries Zstandard level 6 on the
original SR01 file and checks its round trip. The fallback keeps the smallest of
the packed, Zstandard and dictionary archives. Their distinct file signatures
identify the decoder. Sizes exclude shared code and working memory. The program
holds the full table in memory, and these archives support sequential decoding.
A long chain of references can make reading a single entry expensive.

## Results

In the CSVs, `one_row` and `many_row` allow one encoding per row. `one_split`
and `many_split` allow switching. The last three columns give the leaf count,
number of distinct referenced rows and bytes spent on node tags and references
for `many_split`, even when a fallback won. `chosen` includes the fallback.

### Planted formulas

For each of the [controls](controls.csv), generate 1,024 Entities and one or
four independent random templates. For each row choose one template and add a
random constant modulo 16. For the switching cases repeat the choice
independently every 256 columns. We chose boundaries aligned with the search
grid. The noisy case adds a random nonzero offset at each position with
probability 1%. The shuffled case permutes the switching case's ranks.

| Input                      | Zstandard | One reference with splits | Many references by row | Many with splits | Selector bytes |
| -------------------------- | --------: | ------------------------: | ---------------------: | ---------------: | -------------: |
| One template               |    19,821 |                     3,582 |                  3,582 |            3,582 |          3,059 |
| Four templates             |    59,786 |                   195,702 |                  7,677 |            7,677 |          3,019 |
| Four, switching            |    65,505 |                   202,939 |                136,914 |           22,662 |         15,165 |
| Four, switching with noise |    80,717 |                   208,688 |                146,452 |           40,508 |         15,253 |
| Shuffled                   |   261,913 |                   263,172 |                263,172 |          263,172 |          1,023 |

All packed inputs take 261,898 bytes. For the clean switching control, two
thirds of the final 22,662 bytes describe choices. The search used 505 different
earlier rows to reconstruct a table made from four templates. It can reuse a
transformation of an earlier template without identifying the original four
functions.

### Other inputs

On the [17 existing lists](panel.csv), six dictionary archives beat both
fallbacks. The mixed word list illustrates why we need a general compressor in
the comparison. Switching reduced 262,104 bytes to 180,033, yet Zstandard alone
took 86,625.

| Input              | Zstandard | One reference with splits | Many references by row | Many with splits |
| ------------------ | --------: | ------------------------: | ---------------------: | ---------------: |
| Graph              | 3,236,175 |                 3,940,337 |              1,977,244 |        1,825,627 |
| Word vectors       | 7,417,625 |                 7,103,987 |              6,107,966 |        6,096,001 |
| Handwritten digits | 5,292,567 |                 4,926,829 |              3,261,105 |        3,259,969 |
| Votes              |    38,472 |                    36,531 |                 21,669 |           21,669 |

We froze the program before running the [24 blind lists](blind.csv). The
following totals include the smaller of packed and Zstandard storage as a
fallback for **each** file in every column.

| Inputs      | One reference with splits | Many references by row | Many with splits |
| ----------- | ------------------------: | ---------------------: | ---------------: |
| Existing 17 |                25,709,392 |             21,598,456 |       21,424,945 |
| Blind 24    |                 1,124,987 |                719,076 |          719,052 |

The many-reference search with splitting improved on the one-reference baseline
on nine blind inputs after fallbacks. The other fifteen tied. The totals
describe these particular lists. How often such structure occurs in future data
remains open.

## Reproduction

Prepare the [original word lists](../../),
[additional completions](../../panel/), [human ratings](../../observed/),
[empirical tests](../../empirical/) and [blind inputs](../). We used GCC 16.2
and Zstandard 1.6.0. The program takes trusted four-bit SR01 files with 2
through 8,192 Entities. Running without arguments generates the controls.

```sh
d=ai/inference/experiments/functional/multiple/dictionary
out=$(mktemp -d)
export LC_ALL=C
g++ -std=c++20 -march=native -O3 -Wall -Wextra "$d/dictionary.cpp" -o "$out/run" -lzstd
"$out/run" > "$out/controls.csv"
"$out/run" tmp/word-ranks/ranks.bin tmp/semantic-ranks/ranks.bin \
    tmp/fc-panel/{addition,animals,automobiles,digits,flat,fruits,furniture,hierarchy,mixed,permuted,quartic,uniform,various,vegetables,votes}.bin > "$out/panel.csv"
"$out/run" tmp/fc-multi/blind/*.bin > "$out/blind.csv"
for name in controls panel blind; do
    diff "$d/$name.csv" "$out/$name.csv"
done
```
