# Inference with a million Entities

On one CPU core, Graph Search built a graph for 5,689,324 decisions and answered
492,000 questions in **770 ms**. The largest peak memory use was **754 MiB**.
The input repeated one word graph 164 times. We also tested a single chain with
a million groups, where answering even one question can require following every
arrow.

These tests measure two fixed inputs. They cover individual Entity decisions and
questions. See the
[algorithms paper](../../../../../algorithms.md#inference-with-a-million-entities)
for the storage requirements of other methods.

## Results

The table gives median milliseconds over 48 repetitions. We took each median
separately, including the median of the total time per run. The last column is
the maximum resident memory recorded across the 48 runs.

| Input and method                   |  Graph | Lists | Queries |  Total | Peak (MiB) |
| ---------------------------------- | -----: | ----: | ------: | -----: | ---------: |
| Chain, Search                      |  58.13 |     — |    6.34 |  64.46 |      165.1 |
| Repeated words, Search             | 727.24 |     — |   42.63 | 769.99 |      754.0 |
| Repeated words, Closure with lists | 729.47 | 29.38 |   38.99 | 798.03 |      754.0 |

On the repeated words, Search won 46 of 48 comparisons including construction.
With construction excluded, Closure won all 48. The median paired ratios of
Search time to Closure time were 0.966 [0.960, 0.970] for the whole batch and
1.095 [1.090, 1.100] for answering alone. The brackets give simultaneous 95%
binomial intervals with a Bonferroni adjustment for these two comparisons. They
assume independent blocks. Background load can correlate consecutive timings.
Repeating the same inputs measures timing variation and gives no estimate of how
often either method wins on other graphs.

## Test inputs

- **Chain.** Entity 0 favors 1 over 2, 2 over 3 and so on through 999,999 over
  1,000,000. The questions compare 1 and 1,000,000 in both orders. Both searches
  traverse 999,999 arrows. There are 499,999,500,000 reachable pairs of
  different groups. We ran Search alone on this input.
- **Repeated words.** The [input generator](inputs.py) checks the digest of the
  [word record](../../#following-chains) from Space AI revision `f2d6e7a`. It
  samples 1,000 questions with two-step inferences and 1,000 recorded decisions.
  For 1,000 more it picks a subject and two of its observed alternatives.
  Questions can repeat. It shuffles the questions and randomly reverses
  alternatives using seed 184711. [Python Graph Search](../../chains.py) gives
  707 first preferences, 962 ties, 774 second preferences and 557 questions with
  all answers possible. The [C++ program](capacity.cpp) shifts all the Entity
  numbers by 6,119 for each successive copy of the decisions and questions. It
  builds one graph with 1,003,516 Entities, 4,953,784 observed pairs, 4,454,404
  groups and 5,189,944 distinct arrows. It processes the questions one copy at a
  time. No question crosses copies. The copies preserve the original path
  lengths and locality within each batch.

Both methods build the [same C++ graph](../gpu/search/index.cpp). Closure then
traverses the graph from each group, recording each strict successor once, and
sorts each list for binary search. It stores 6,325,152 entries and 4,454,406
offsets of four bytes each (43.12 MB). The program reserves space for up to
eight million entries (49.82 MB including offsets) and stops if that limit is
exceeded. A temporary array of marks uses another 17.82 MB. The program never
allocates a full bit matrix.

## Measurement and reproduction

We used Linux, one logical CPU (7) on a Ryzen 9 9950X, GCC 16.2.1 and Python
3.13.15. The [runner](run.py) starts each method in a fresh process, one at a
time, with a 2 GiB address space limit and a 30 second timeout. It shuffles the
three runs within each block using seed 59897 and discards one warm-up block.
The machine was shared with other programs.

Timing begins with the prepared decisions and questions in memory. The query
time includes allocating result and group arrays, converting triples to group
numbers and returning answer masks. The program checks every mask against the
expected answer after timing. Peak resident memory comes from Linux `ru_maxrss`
for the entire C++ process, including inputs, temporary storage and results. The
[smaller Python trials](../#index-and-peak-memory) measured Python allocations
beyond the input and used different questions.

From the repository root, summarize the [saved trials](results.csv) with the
[analysis program](analyze.py).

```bash
pkg=ai.inference.experiments.algorithms.selection.scale
.venv/bin/python -m "$pkg.analyze"
```

To reproduce the trials, choose an available CPU and an empty output directory.

```bash
d=ai/inference/experiments/algorithms/selection/scale
pkg=ai.inference.experiments.algorithms.selection.scale
out=$(mktemp -d)
words="$HOME/projects/space-ai/space/words.csv"
timeout 30s prlimit --as=536870912 -- .venv/bin/python -m "$pkg.inputs" "$words" > "$out/input.txt"
timeout 30s prlimit --as=536870912 -- g++ -std=c++20 -march=native -O3 -Wall -Wextra "$d/capacity.cpp" -o "$out/capacity"
taskset -c 7 .venv/bin/python "$d/run.py" "$out/capacity" "$out/input.txt" "$out/results.csv"
.venv/bin/python -m "$pkg.analyze" "$out/results.csv"
```
