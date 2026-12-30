# Opening a snapshot from the Space AI word demo

For `cat dog man`, starting Python, opening a snapshot and returning the answer
took **21 ms**. Starting the same program and loading `words.csv` took **128
ms**. With the full 26 questions, including Collection questions, the
corresponding times were **23 ms** and **737 ms**. Both paths gave the same
answer on every question.

The [Python reader](demo.py) reads the [C++ writer's](write.cpp)
[snapshot](FORMAT.md). It reuses the demo's path and Agreement logic, matching,
midpoint deductions and exact solver from
[Space AI f2d6e7a](https://github.com/mkanat/space-ai/tree/f2d6e7a). The input
consists of 34,691 decisions about individual Entities.

## Fresh process timings

These are median milliseconds across 16 paired repetitions. Wall and CPU times
include Python startup, imports, opening the input, computing the answers,
emitting a string of answer masks and exiting. The last two columns measure
phases inside the process. The query phase includes looking up the labels and
making the questions. Each column has its own median.

| Questions | Input            |   Wall |    CPU |    Load |   Query |
| --------- | ---------------- | -----: | -----: | ------: | ------: |
| One       | CSV              | 127.74 | 127.10 | 101.446 |   0.042 |
| One       | Search           |  21.17 |  20.87 |   0.039 |   0.083 |
| One       | Search with bits |  20.85 |  20.60 |   0.051 |   0.078 |
| One       | Lists            |  21.06 |  20.79 |   0.040 |   0.076 |
| One       | Lists with bits  |  21.03 |  20.77 |   0.054 |   0.075 |
| Demo      | CSV              | 736.68 | 734.31 | 101.436 | 606.621 |
| Demo      | Search           |  25.50 |  25.21 |   0.040 |   4.497 |
| Demo      | Search with bits |  22.56 |  22.27 |   0.051 |   1.544 |
| Demo      | Lists            |  25.46 |  25.16 |   0.040 |   4.403 |
| Demo      | Lists with bits  |  22.43 |  22.14 |   0.052 |   1.435 |

For one question the benefit comes from avoiding CSV parsing and graph
construction. The already loaded Python objects answered that question faster.
The ratio of CSV to Search with bits was 6.08 [5.76, 6.18] for the whole process
and 0.51 [0.45, 0.65] for the query phase.

Across the 26 questions, CSV took 32.67 [31.04, 33.56] times as long as Search
with bits including startup. With the bits, switching from Search to Lists saved
about 0.11 ms in the query phase. The ratio for the whole process was 1.001
[0.957, 1.059]. The demo alone gives little reason to choose between the two
reachability methods.

## One extra bit per group

Some unbalanced Collection questions can be shown to have multiple possible
answers if a particular distance has no incoming comparison, including a tie.
For example, the demo asks whether cat favors kitten or (cat, dog). The compiled
graph has merged tied pairs. The reader therefore checks whether the group has
exactly one member and no incoming strict arrow. Without an index this can
require scanning every pair and arrow.

The reader tests a separate 3,396-byte vector for the 27,161 groups. Bit `i % 8`
of byte `i // 8` is set if group `i` passes both conditions. The experiment
precomputes these bits before the trials and charges loading them to the timed
reader. Adding them reduced the query phase by a factor of 2.91 [2.86, 2.95]
with Search and 3.06 [3.02, 3.10] with Lists. For production, the compiler could
use the group sizes and incoming counts it already has and store this vector in
the same file. The independent check compares the bit test with incoming
comparisons from the CSV for all 30,206 observed pairs. It also verifies all
34,691 recorded answers against each snapshot.

## Exact inference

For each call to the exact solver, the adapter reads the decision components of
all Entities left after cancellation and restores the selected decisions in
input order. The read-only adapter skips caching inferred edges and makes six
exact calls, each selecting two decisions. The mutable demo made five calls in
the original profile. The small components in the demo are unusually favorable.
The adapter stops with an error if a call would pass more than 100 decisions to
the solver. It is a benchmark for these questions on trusted snapshots and
provides no bound on exact solver cost in general.

## Reproduction

From the axioms root, use the Space AI Python 3.15 environment with Space AI on
the module path. The commands below build both files in a new directory. The
largest strict list in these word data has 70 entries, so the limit of 128
retains every list.

```sh
d=ai/inference/experiments/algorithms/compiler/snapshot
out=$(mktemp -d)
export PYTHONPATH="$HOME/projects/space-ai"
py="$PYTHONPATH/.venv/bin/python"
g++ -std=c++20 -O3 "$d/write.cpp" -o "$out/write"
"$out/write" "$PYTHONPATH/space/words.csv" "$out/words-search.space" 0
"$out/write" "$PYTHONPATH/space/words.csv" "$out/words-lists.space" 128
taskset -c 7 timeout 90s prlimit --as=2147483648 -- "$py" -B "$d/demo.py" "$out" "$out/demo.csv"
"$py" -B "$d/demo.py" --check "$out"
"$py" -B "$d/demo.py" --summarize "$d/demo.csv"
```

The [saved trials](demo.csv) used Python 3.15.0rc3 on Linux, with the same
launcher for all methods. One discarded block warmed the operating system cache.
Every timed trial started a fresh process. The harness shuffled question batches
and methods within each block and ran them serially on logical CPU 7.
Compilation and generating the bit vectors are one-time costs outside these
timings. Other workloads can affect the measurements.

Ratios are medians of paired ratios. Brackets give simultaneous 95% intervals
from the binomial sign test with a Bonferroni adjustment for 16 contrasts. These
compare CSV to Search with bits, Search with bits to Lists with bits, and each
snapshot to its variant with bits, for two question batches and two timers (wall
and query). The calculation assumes independent timing blocks. The fixed
questions measure timing variation on these inputs only.
