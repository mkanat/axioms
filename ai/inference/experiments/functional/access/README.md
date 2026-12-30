# Direct access through shared palettes

**Learn small sets of ranks that occur together.** On both frozen four-bit lists
the smallest of our four layouts used groups of 16 entries. It saved 47.5% on
the [graph list](../../algorithms/compiler/functions/) and 10.9% on the
[word vector list](../../algorithms/compiler/functions/semantic/). Every
position was checked against the original. The encoder only used the packed
list.

## Deriving the lookup function

Divide the input into consecutive groups. A palette maps small local integers
back to original ranks. Give each palette a four-bit number. The number of one
bits in that number is the local bit width. This gives one palette of size one,
four of size two, six of size four, four of size eight and one of size sixteen.
The last can encode anything. With 16 entries per group the payload costs
exactly two bytes per one bit.

Count how often each subset of ranks appears as the set of distinct values in a
group. Visit the palettes from smallest capacity to largest. For each palette
select the subset of that capacity that covers the most remaining groups. Remove
the groups it covers and continue. The [encoder](palette.cpp) sums the histogram
over subsets by adding along one bit at a time. Training cost grows
exponentially in the number of distinct values. This experiment specializes to
sixteen possible ranks.

For every 16 groups, store the sixteen palette numbers in one 64-bit word along
with a 32-bit offset to the first group's data. To look up an entry, identify
the group by division. Count the one bits in the preceding palette numbers
within its word. Multiply this count by two and add the offset. That locates the
start of the group's codes. The group's own palette number gives the width
needed to read the entry, and the palette gives its value.

For example, suppose the first three palette numbers are 0000, 0101 and 0111.
The third group starts four bytes into the payload. Its fifth code starts twelve
bits into that group and occupies three bits. No other rank has to be decoded.

[Parquet dictionary encoding](https://github.com/apache/parquet-format/blob/master/Encodings.md)
uses packed dictionary indexes.
[Directly Addressable Codes](https://lbd.udc.es/Repository/Publications/Drafts/1349953140006_paperDACs.pdf)
use counts of preceding bits to locate further pieces of variable-length values.
The layout here uses that idea to locate whole groups.

## Size and speed

Exact bytes count the ten-byte header, all 256 palette bytes, the directory, the
payload, group padding and two guard bytes for the final read. For other group
sizes multiply each prefix count by the group size divided by eight.

| Group  | Graph bytes | Vector bytes | Graph ns | Vector ns |
| ------ | ----------: | -----------: | -------: | --------: |
| Packed |   9,359,021 |    9,359,021 |     4.58 |      4.85 |
| 8      |   5,182,677 |    8,402,682 |     4.35 |      5.40 |
| 16     |   4,908,870 |    8,334,274 |     4.22 |      5.60 |
| 32     |   5,039,696 |    8,521,012 |     3.93 |      5.72 |
| 64     |   5,347,100 |    8,833,404 |     3.76 |      5.61 |

The [prewarmed trials](results.csv) report median time per rank in 32 randomized
blocks after discarding one block. Each method reads 262,144 uniform random
positions after an untimed pass with other random positions. We checked every
output outside the timer. Inputs are already indexes. Times include writing
output bytes. Other jobs ran on the machine.

A [second prewarmed run](repeat.csv) gave 4.47 versus 5.14 ns for groups of 16
and packed on graph, and 6.50 versus 5.45 ns on vector.

[Rotating between methods](rotating.csv) without prewarming each one changed the
comparison. Groups of 16 took 13.05 versus 10.40 ns for packed on graph, and
19.24 versus 11.03 ns on vector. The lookup loads the directory before it can
locate the payload. Choose this representation for its size when the extra
access cost is acceptable. Keep packed data if that is smaller or faster for the
workload.

## Reproduction

From the repository root with both earlier lists available, using GCC 16.2.1 on
a Ryzen 9 9950X under Linux, run the following commands.

```sh
d=ai/inference/experiments/functional/access
out=$(mktemp -d)
g++ -std=c++20 -Wall -Wextra -march=native -O3 "$d/palette.cpp" -o "$out/lookup"
taskset -c 8 "$out/lookup" tmp/word-ranks/ranks.bin tmp/semantic-ranks/ranks.bin > "$out/results.csv"
taskset -c 8 "$out/lookup" tmp/word-ranks/ranks.bin tmp/semantic-ranks/ranks.bin no-prewarm > "$out/rotating.csv"
```
