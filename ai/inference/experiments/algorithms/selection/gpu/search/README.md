# Should we search a word graph on the integrated GPU?

For the largest batch we could ask using observed word pairs, **the Radeon beat
one CPU core but lost to four and sixteen**. For 3,000 questions even one CPU
core was faster. This experiment asks for every possible answer to an individual
Entity question from a consistent record of individual Entity decisions.

## How we represented the comparisons

Give each word a 32-bit number. Give each unordered pair that occurs in the
decisions its own number. Merge tied pairs, then number the groups so every
strict arrow leads to a larger number. Keep a list of outgoing arrows for each
group. Working backward, record the largest number reachable from each group.

To compare two groups, search from the lower number toward the higher. Skip any
branch whose largest reachable number is too small. A path forces the
preference. Identical groups give a tie. If neither is true, all three answers
are possible. A previously unseen pair also leaves all three answers possible.

The [C++ implementation](index.cpp) marks each group it visits. The
[GPU shader](search.wgsl) runs one search per invocation with space for eight
pending groups. It can revisit a group. If it needs more space or would examine
a 49th arrow, it signals the CPU to finish that question from scratch. The host
includes these retries in the GPU time. This happened on **118 of 756,915**
questions in the full word batch, but on **93%** of the dense synthetic
questions.

## How much do additional CPU cores help?

This [follow-up](scale.py) used a previously built graph. Each timed method
starts with triples of word IDs and ends with all answer sets in host memory.
The named number of CPU cores converts triples to pairs of group IDs in both
methods. Those cores also do the searches in the CPU method. The GPU method
includes sending the queries, dispatching, reading back the answers and retrying
overflows on one core.

| Questions                  | CPU cores | CPU ms | GPU ms |  GPU time / CPU time |
| -------------------------- | --------: | -----: | -----: | -------------------: |
| 3,000 with two-step proofs |         1 |  0.080 |  0.302 | 3.797 [3.261, 5.402] |
| 65,536                     |         4 |  0.717 |  1.214 | 1.673 [1.275, 2.431] |
| 262,144                    |        16 |  1.676 |  2.762 | 1.789 [1.091, 2.519] |
| 756,915                    |         1 | 15.740 | 13.717 | 0.868 [0.835, 0.901] |
| 756,915                    |         4 |  4.758 |  8.138 | 1.711 [1.551, 1.891] |
| 756,915                    |        16 |  2.475 |  6.778 | 2.787 [1.536, 3.448] |

For the first three sizes the table shows the fastest median CPU configuration
among 1, 4 and 16 cores. We report all three for the largest batch. Each of 48
fresh blocks ran all six methods in shuffled order. The
[paired records](scale.csv) cover 52,204,560 question occurrences per method.
Changing the OpenMP team size, including waking workers, can affect times on
small batches.

## What if we have to build the graph?

In our [first experiment](measure.py) we measured graph construction and
conversion of the question triples once per block and charged the same time to
both methods. We used one CPU core and randomized which search ran first. The
fresh times also include GPU buffer allocation, graph upload and synchronization
for the GPU method. Reuse omits graph construction and upload. Both include
question conversion, all query transfers and retries.

| Questions                  | Fresh CPU ms | Fresh GPU ms | Reuse CPU ms | Reuse GPU ms |
| -------------------------- | -----------: | -----------: | -----------: | -----------: |
| 3,000 held out             |        2.736 |        4.308 |        0.123 |        0.548 |
| 3,000 with two-step proofs |        2.383 |        3.344 |        0.106 |        0.519 |
| 65,536                     |        3.696 |        4.672 |        1.445 |        1.880 |
| 262,144                    |        7.844 |        8.909 |        5.570 |        5.578 |
| 756,915                    |       22.733 |       22.378 |       20.287 |       18.470 |
| Dense synthetic, 3,000     |        0.979 |        1.863 |        0.361 |        0.791 |
| Dense synthetic, 262,144   |       27.173 |       30.362 |       26.578 |       28.833 |

The [first run](results.csv) covered 65,075,472 question occurrences per method.
On 756,915 word questions, the paired CPU/GPU ratio was 1.037 [0.981, 1.071]
with fresh construction, 1.085 [1.061, 1.124] with reuse and 1.288 [1.211,
1.338] if we also start with group IDs already in hand. Only the last two
comparisons clearly favor the GPU. The first run pinned the process to CPU 10.
The follow-up allowed 16 physical cores and also changed the seeds and the
timing of question conversion. Compare methods within each run.

## Inputs and checks

The [Space AI snapshot](../../../#following-chains) contains 34,691 decisions.
For each subject we take pairs of distinct alternatives for which both distances
from the subject occurred in the input. This gives 756,915 questions, including
recorded decisions. We [sample](samples.py) without replacement and randomize
orientation. The held-out and two-step samples use the earlier study's
generators. The dense control uses the same sampling procedure on all distances
in a new 96-Entity record per block. We checked every answer set against graph
search, transitive closure, known two-step consequences or the dense generator's
complete orders. No disagreements occurred.

Times are medians. Intervals use the 14th and 35th ordered paired ratios of 48
blocks, a two-sided binomial interval with at least 95% simultaneous coverage
under independent blocks after Bonferroni correction for 21 comparisons in the
first run and 12 in the follow-up separately. The two runs use reciprocal ratio
conventions as labeled. The estimates describe resampling and timing on one
machine and corpus. Each run discards a warm-up block and excludes reading the
file, sampling, validation, compilation and device startup. In the first run
device and pipeline creation alone took 300 ms.

## Reproduction

Run from the repository root with a hardware Vulkan adapter, uv, GCC and OpenMP.
We used a Ryzen 9 9950X, its integrated Radeon (RADV RAPHAEL_MENDOCINO, Mesa
26.3.2), GCC 16.2.1 and wgpu 0.33.0. Adjust the CPU numbers to match the
machine.

```sh
DIR=ai/inference/experiments/algorithms/selection/gpu/search
WORDS="$HOME/projects/space-ai/space/words.csv"
OUT=$(mktemp -d)
export PYTHONPATH=. PYTHONHASHSEED=0
taskset -c 10 uv run --no-project "$DIR/measure.py" "$WORDS" "$OUT/results.csv"
taskset -c 0-15 env OMP_DYNAMIC=FALSE OMP_WAIT_POLICY=PASSIVE OMP_PROC_BIND=TRUE \
  OMP_PLACES='{10},{11},{12},{13},{14},{15},{0},{1},{2},{3},{4},{5},{6},{7},{8},{9}' \
  uv run --no-project "$DIR/scale.py" "$WORDS" "$OUT/scale.csv"
python3 "$DIR/summarize.py" "$OUT/results.csv" "$OUT/scale.csv"
```
