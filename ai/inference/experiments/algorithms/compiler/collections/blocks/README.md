# Compressing groups of individual answers inside a larger Universe

Finding many small sets with the same individual answers as equally spaced lines
saves little space if comparisons between sets still need independent ranks.
**Test the structure of the distances between groups as well.** We tried both
kinds of compression on complete synthetic records of 4,096 Entities. All the
methods keep exact individual answers, including comparisons involving Entities
from multiple groups.

## What a local description leaves out

Suppose the individual answers within A, B, C, D agree with the positions 0, 1,
2, 3. The
[simple Collection decisions for a line](../../../../../../inference.md#minimum-decisions-with-collections)
can describe that local pattern. Now add Entity X. Give every distance to X the
same rank. It could be below every internal rank or above them all. Both
assignments are consistent. For instance, choose lengths in rank order close
enough to the sides of a regular simplex. The four local answer sets stay the
same, and all comparisons by X are ties, yet **A's preference between B and X
reverses**.

Treating the line as a geometric fact would also be wrong. No point can be
equidistant from three distinct collinear points. These inputs admit the
individual answer pattern of an equally spaced line, without implying actual
collinearity. The compiler uses the spacing pattern to predict integer ranks and
stores corrections. It supplies no new Collection evidence.

## Local compression

Partition $n$ Entities into equal blocks of $m$ members. At most $(m-1)/(n-1)$
of the unordered pairs lie inside a block. Even if the internal descriptions
were free, at $n=1{,}000{,}000$ and $m=64$ this would save at most **0.0063%**
of a fixed-width pair table if every other entry stays as it is.

In the [experiment](tiles.cpp) the dense baseline stores a 16-bit rank per
unordered pair, taking 16,773,184 bytes with a 64-byte header. The local index
stores one 32-bit location per Entity to undo the random permutation of Entity
IDs, a directory of 64-bit offsets for internal blocks, the same header and the
rank data. For each block it stores the most common global rank at each gap in
positions, plus a sorted list of exceptional pair positions and their true
ranks. A block with no exceptions and strictly increasing gap ranks passes our
test for the line pattern. Other blocks can still compress. Use raw ranks
whenever they take less space or tie.

Each pair of different blocks uses a dense rectangle of ranks. This makes the
comparison between an internal and an external rank exact. All internal records
except the random, half and noisy controls have the line pattern in every block.
External ranks here are independent.

| Condition         | Block size | Blocks passing the test | Local bytes | Change from dense |
| ----------------- | ---------: | ----------------------: | ----------: | ----------------: |
| Random control    |         64 |                 0 of 64 |  16,790,088 |            +0.10% |
| All               |          4 |          1,024 of 1,024 |  16,791,624 |            +0.11% |
| All               |         16 |              256 of 256 |  16,737,864 |            −0.21% |
| All               |         64 |                64 of 64 |  16,540,104 |            −1.39% |
| All               |        256 |                16 of 16 |  15,753,384 |            −6.08% |
| Half              |         64 |                32 of 64 |  16,665,096 |            −0.64% |
| 5% internal noise |         64 |                 0 of 64 |  16,565,852 |            −1.24% |

With all 64 blocks passing, random questions took 28.33 ns with the local index
and 15.04 ns with dense ranks. The paired time ratio was 1.89 [1.83, 1.95]. On
questions entirely inside one block, the ratio was 0.29 [0.25, 0.32]. With one
internal and one external alternative, the ratio was 1.95 [1.77, 2.01]. Consider
a local shortcut if the actual questions are concentrated within blocks.

## Compressing the rectangles

We gave each pair of 64-member blocks one shared external rank and replaced a
fraction of the external entries with fresh random ranks. All internal blocks
still have the line pattern. Each rectangle and internal block now has an offset
in the directory. In a rectangle, store the most common rank and represent any
exceptions by one of two methods.

- **List.** Save a 16-bit position and a 16-bit replacement for each exception
  in increasing position order. Use binary search.
- **Bitmap.** For each run of 64 entries, save a 64-bit mask and the number of
  exceptions before that run in 16 bits. If a bit is set, count the earlier set
  bits in that mask and add the saved count to find the replacement in a flat
  16-bit array. Omit these masks and counts entirely in a rectangle without
  exceptions.

If the predicted values and corrections would cost as much as a raw rectangle,
keep the raw rectangle. The directory can still cost more than the saving.
Choose a dense file if it is smaller overall.

| External noise | List bytes | Bitmap bytes | Dense ns | List ns | Bitmap ns | Bitmap / dense time |
| -------------- | ---------: | -----------: | -------: | ------: | --------: | ------------------: |
| 0%             |     45,192 |       45,192 |    11.31 |    3.68 |      3.77 |   0.33 [0.31, 0.37] |
| 1%             |    375,020 |    1,500,346 |    11.81 |   49.95 |      7.14 |   0.60 [0.53, 0.67] |
| 10%            |  3,350,380 |    2,988,026 |    13.58 |   99.82 |     14.06 |   1.04 [0.97, 1.13] |
| 50%            | 16,456,220 |    9,593,042 |    15.54 |   89.42 |     41.14 |   2.65 [2.54, 2.79] |

The times are median nanoseconds per random question in resident batches. At 0%
noise a dense table packed to the actual level count would take 12,579,904
bytes. Every other input needs the full 16 bits in this layout. Only the 16-bit
baseline is timed. At 1% noise the bitmap traded more space than a list for
faster reads. At 10% it saved space against both alternatives, and its speed
difference from dense was inconclusive.

## Inputs and verification

The encoder receives candidate membership and within-block order. It checks the
rank table directly. This is a favorable test that excludes the cost of
discovering candidate blocks. All levels are ranks on unordered pairs with
unused values removed. Such symmetric ranks can be realized near an equilateral
drawing, and providing the consecutive comparisons for each subject would force
every individual answer. The experiment starts after that compilation stage.
Only original decisions or their logical equivalents should supply evidence for
Collection inference.

We verified reconstruction of every rank in every variant, giving 276,756,480
pair checks. We also compared the answer for each of 25,952,256 timed questions
in each of the three compressed variants with its dense answer. Each of 11
inputs had three workloads. Each workload used one warm-up batch and 24 paired
batches of 32,768 fresh questions with randomized method order. Workload 0
samples distinct Entities uniformly, workload 1 samples within the subject's
block and workload 2 uses one internal and one external alternative. Peak
process memory across all layouts together was 102,132 KiB.

The [report](report.py) computes median paired time ratios with simultaneous 95%
intervals from binomial tails adjusted for 198 contrasts by Bonferroni. The
calculation assumes independent batches. Timing variation on these fixed inputs
cannot establish how often similar blocks occur in real data. Measurements
include two rank lookups and emitting the answer, with integer IDs already
supplied. Only arrays and the header count toward the layout sizes. The common
label index, source decisions, compiler working storage, file operations and
runtime object overhead are excluded.

From the axioms root, reproduce the [trials](results.csv) on Linux using

```sh
d=ai/inference/experiments/algorithms/compiler/collections/blocks
out=$(mktemp -d)
locked=(flock /tmp/axioms-compiler-bench.lock taskset -c 7 timeout 110s prlimit --as=3221225472 --)
"${locked[@]}" g++ -std=c++20 -O3 -march=native -Wall -Wextra "$d/tiles.cpp" -o "$out/tiles"
"${locked[@]}" "$out/tiles" > "$out/results.csv"
.venv/bin/python -m ai.inference.experiments.algorithms.compiler.collections.blocks.report "$out/results.csv"
```
