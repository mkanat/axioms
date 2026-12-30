# Combining functions by arithmetic on their results

Two Entities might be far apart on one scale and close on another. Suppose we
use the larger gap as their rank minus one. Each Entity has two hidden numbers
$x_i$ and $y_i$. We want to recover

$$
r(i,j) = 1+\max(|x_i-x_j|, |y_i-y_j|).
$$

If A has numbers $(2,5)$, B has $(9,7)$ and C has $(3,1)$, the first gap decides
$AB$ and the second decides $AC$. The ranks are 8 and 5. **The reader can tell
which function wins just by computing the two gaps.** No additional bit per pair
is necessary.

The [search](fit.cpp) found this rule and numbers reproducing all 523,776 ranks
in a synthetic test. We chose the list of candidate operations knowing the rule.
The search received the ranks alone. Other tests below show failures even with
the correct rule among the candidates.

## Selecting both functions and their combination

Each hidden number runs from 0 through 15. One function takes a number from each
Entity and returns one of eight results.

| Name  | Operation                                                                        |
| ----- | -------------------------------------------------------------------------------- |
| gap   | Absolute difference                                                              |
| wrap  | Remainder of the sum after division by 16                                        |
| xor   | Bitwise exclusive OR                                                             |
| max   | Larger number                                                                    |
| min   | Smaller number                                                                   |
| mean  | Average rounded down                                                             |
| sat   | Sum capped at 15                                                                 |
| width | Number of binary digits needed to write the exclusive OR, zero for equal numbers |

For the baseline we fit one such function. For two functions we try all 36
unordered pairs of these operations, including repeats. We combine the two
results with any of the first seven operations. This gives 252 candidate
formulas. All are symmetric in the Entities. Each formula predicts the rank
minus one. For example, `min(gap.xor)` means take the smaller of the first
coordinates' gap and the second coordinates' exclusive OR.

1. Select a fixed random sample of 80 Entities. Fit every formula on this sample
   twice, once minimizing the number of mistakes and once minimizing the sum of
   the absolute errors.
2. Try three starting assignments of the first coordinate. Use a rank with a
   chosen Entity, a random number or the average of the row rounded down. For
   this initialization the diagonal value is zero. Initialize second coordinates
   randomly.
3. Holding all other numbers fixed, try all 16 values for one coordinate of one
   Entity. Keep a change if the total error goes down. Repeat on the other
   coordinate and the remaining Entities. On alternating passes also try
   starting the two coordinates afresh for each Entity. Use at most seven passes
   per start.
4. For each loss keep the two best formulas of each kind. For these finalists
   try all 16 or 256 assignments for each sample Entity against the others, one
   Entity at a time, for up to ten passes. Then use these sample Entities as
   references to assign numbers to the entire list.
5. Improve each coordinate using all other Entities. Take one pass on lists over
   1,200 Entities and up to ten passes on smaller ones. Encode and check every
   finalist. Keep the shortest file in each family.

These steps search for good assignments. They can settle on incorrect ones. The
best formula under either error measure on the sample can also cost more bytes
than another formula once we encode every correction.

## Verification and storage

A nine-byte header stores a four-byte format tag, a two-byte count of Entities
and three one-byte operation codes. A single function uses one four-bit number
per Entity, two to a byte. A combination uses a full byte per Entity. At each
position subtract the prediction from the required value and take the remainder
modulo 16. If any prediction is wrong, compress this entire sequence of
differences with Zstandard level 2, one byte per entry before compression. This
layout needs sequential decoding in the presence of errors. When all predictions
are correct we can look up any rank directly using two Entity labels.

The program reads the header and all the labels back from the encoded byte
array, decompresses any differences, adds them back modulo 16 and verifies every
entry. The original packed list and a direct compression of the rank-minus-one
bytes with the same compressor and a six-byte header are additional options. For
comparisons below, the single-function baseline includes both fallbacks. Adding
combinations also retains that full baseline. The CSV columns `bytes1` and
`bytes2` report the two model sizes before fallbacks, and `model1` and `model2`
include just the headers and labels.

## Tests with known combinations

We drew two random four-bit numbers for each of 1,024 Entities. The five rules
below used the same hidden numbers. The [controls](controls.csv) also include a
second run of each rule with about 1% of the ranks changed at random.

| Generating rule | Baseline bytes | Combined bytes | Wrong ranks before correction |
| --------------- | -------------: | -------------: | ----------------------------: |
| max(gap.gap)    |         64,457 |          1,033 |                             0 |
| mean(gap.gap)   |         75,924 |         45,410 |                        79,409 |
| min(gap.xor)    |         82,062 |          1,033 |                             0 |
| wrap(wrap.max)  |         17,939 |          6,356 |                        52,975 |
| max(gap.max)    |         35,383 |          1,316 |                            47 |

All five winners used the same operations as the generators. Only two recovered
the entire table without corrections. The 52,975 errors for the sum of two
functions cost fewer bytes than the 79,409 for the average because the
differences themselves were much easier to compress. On all five noisy tests,
the combined representation still beat the baseline.

### A necessary number of labels

For each Entity after the first 80, write its 80 ranks with those first
Entities. Count the distinct rows. If two Entities use the same label and our
function uses only those labels, their rows must agree. The count, reported as
`min_labels`, is therefore a lower bound for any exact function of two labels.
With $d$ distinct rows and room for $k<d$ labels we need at least $d-k$
corrections, since each altered pair can affect at most one of these restricted
rows.

On the first control the bound was 246 labels. No function of a single four-bit
coordinate per Entity could succeed without corrections. The two coordinates
together permit 256 labels. This comparison measures the benefit of the
additional stored information as well as the combination rule. It leaves open
how a different function using one eight-bit number per Entity would fare.

## Other lists

We used the four-bit versions of the [17 earlier lists](../../panel/). The
[results](results.csv) show an improvement on six lists after allowing a
combination. Their total size across all 17 fell from 27,139,560 to 26,628,269
bytes, a saving of 1.88%. The largest contribution came from the handwritten
digits, 5,870,896 to 5,490,454 bytes. The word-vector list improved by 128,000
bytes. On the graph list the second function reduced the number of mistakes by
261,804 yet increased the size by 8,575 bytes. Neither word list approached the
best [earlier archive](../../).

We froze the program before running the [blind comparison](../). Combinations
beat the baseline on [seven of 24 inputs](blind.csv). The total fell from
948,151 to 888,897 bytes, a saving of 6.25%. For `u114` the combination
`max(gap.wrap)` brought the size down from 35,239 to 14,422 bytes. For `u122`,
`gap(wrap.sat)` reproduced all 294,528 entries exactly with 777 bytes. A single
number sufficed on `u105` and `u115`, where the search found exact sums
modulo 16. In these last two cases adding the second coordinate doubled the
label cost with no benefit.

## Reproduction

Prepare the input lists using the links above. Run from the repository root with
GCC 16.2.1, libstdc++ and Zstandard 1.6.0. The program accepts SR01 files with
16 ranks and 120 to 6,119 Entities. It expands each matrix in memory and fits
one input at a time. Other standard libraries might give a different shuffle of
the sample.

```sh
d=ai/inference/experiments/functional/multiple/algebra
out=$(mktemp -d)
export LC_ALL=C
g++ -std=c++20 -Wall -Wextra -march=native -O3 "$d/fit.cpp" -o "$out/fit" -lzstd
"$out/fit" > "$out/controls.csv"
"$out/fit" tmp/fc-multi/blind/*.bin > "$out/blind.csv"
"$out/fit" tmp/fc-panel/*.bin tmp/word-ranks/ranks.bin tmp/semantic-ranks/ranks.bin > "$out/results.csv"
for name in controls blind results; do
    diff "$d/$name.csv" "$out/$name.csv"
done
```
