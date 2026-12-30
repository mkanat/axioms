# Compiling and reading a word snapshot

The [C++ compiler](write.cpp) reads a word CSV, checks the comparisons for
consistency, builds the indexes and writes a [binary file](FORMAT.md). The
[Rust reader](read.rs) opens that file with a read-only memory mapping. It takes
three sense labels, finds the two distance groups and answers the question. The
[Python reader](DEMO.md) also uses Space AI to answer Collection questions on
the original word data.

## Results

Times are medians in milliseconds. File sizes are decimal MB. Peak is the
maximum compiler process high-water mark in MiB across the measured runs. See
[the inputs](INPUTS.md) for how the questions were selected. The two large
records are synthetic. Both have over a million Entities and several million
decisions. Neither is complete.

| Input     | Index  | File MB | Peak MiB | Compile | First process | Repeat process | 12,000 queries |
| --------- | ------ | ------: | -------: | ------: | ------------: | -------------: | -------------: |
| Words     | Search |    1.44 |     15.9 |     8.9 |          2.20 |           1.56 |           1.72 |
| Words     | Lists  |    1.70 |     15.9 |     9.5 |          2.31 |           1.51 |           1.64 |
| Words     | DFS    |    1.55 |     15.9 |     9.5 |          2.24 |           1.50 |           1.68 |
| Copies    | Search |  238.96 |    347.3 |   1,804 |          9.98 |           1.70 |           9.01 |
| Copies    | Lists  |  282.08 |    347.3 |   1,685 |          9.70 |           1.69 |           8.05 |
| Copies    | DFS    |  256.78 |    378.3 |   1,672 |          9.25 |           1.69 |          10.53 |
| Connected | Search |  192.20 |    285.5 |     974 |         10.54 |           1.73 |          42.54 |
| Connected | Lists  |  296.16 |    356.1 |   1,264 |         12.50 |           1.74 |          43.47 |
| Connected | DFS    |  203.75 |    301.1 |     973 |          9.31 |           1.71 |          15.46 |

**Single question.** Both process columns include startup, opening the file,
looking up three labels, answering, printing and exiting. For the first we asked
Linux to evict the private snapshot's cached pages using `POSIX_FADV_DONTNEED`.
The kernel can ignore that advice. We then launched a second process with the
same question. We neither flushed the system cache nor evicted the reader
executable. The time for this second launch showed no clear difference between
index types on any input. On Connected, the first launch with lists was slower
than Search or DFS.

**Batches.** We warmed the file cache before the batch trials. The last column
times only the questions in a fresh process. It includes label lookup, mapping
faults during queries and writing results to memory. It excludes process
startup, opening the file, reading the test questions and checking the answers.
A process running a single query can cost as much as an entire batch on the
original file.

- On Words, the batch timings did not distinguish the three methods.
- On Copies, Search took 1.124 [1.070, 1.170] times as long as Lists. Lists
  added 43.12 MB to the file.
- On Connected, Search took 2.749 [2.692, 2.796] times as long as DFS. DFS added
  11.55 MB. Lists added 103.96 MB and still required fallback for 2,781,119 of
  2,887,679 rows. Search and Lists were indistinguishable on the batch. Long
  paths make lists expensive even with few direct arrows.

## Methods

All three variants assign label IDs in encounter order, compare the full UTF-8
label after hashing, group observed pairs by smaller ID, sort within each row
and merge ties. They store explicit decisions, a component index for selecting
relevant facts, sorted pair rows, a graph of strict arrows and each group's
largest reachable number. All three check for a strict cycle.

- **Search** uses a topological order. Search only toward larger groups, pruning
  branches whose largest reachable number is below the target.
- **Lists** adds sorted lists of reachable groups in reverse topological order.
  Form each list from direct successors and their lists, keeping at most 1,024
  distinct successors per row and at most eight entries per group on average, up
  to 64 million entries in total. Reserve room for a marker for each remaining
  row. A missing child list, a long row or an exhausted budget causes the
  compiler to store a fallback marker. A lookup in such a row uses Search. These
  limits were experiment parameters.
- **DFS** renumbers groups in reverse depth-first finishing order and stores one
  extra 32-bit upper endpoint per group. A target within the source's tree
  interval has a path. For all other targets use Search with the same pruning as
  before. The [separate reachability study](../reach/) tests more labels and
  other graph shapes.

The [build measurements](builds.csv) cover parsing through closing the file,
excluding a subsequent `fsync`. There were eight measured builds per case and
method after warm-up. Build times are descriptive. They varied with load, so the
small differences between medians do not establish a build winner. The operating
system may include the parent process's memory before executing the writer in
its peak, particularly for the smallest case.

The [read measurements](lookups.csv) use 32 paired blocks per input and workload
after warm-up, with method order shuffled inside each block. Each block uses the
same question or batch for every method and checks every mask. The brackets give
simultaneous 95% intervals for median paired time ratios using binomial tails
adjusted for all 27 pairwise time comparisons. This assumes independent blocks.
The machine was shared and load can correlate successive runs. The fixed batches
measure timing variation on these inputs.

## Reproduction

We used Linux on a Ryzen 9 9950X with GCC 16.2.1, Rust 1.100.1 and Python
3.13.15. From the axioms root, follow [input preparation](INPUTS.md), then run
the commands below in a directory with room for the generated inputs and about
1.5 GB of snapshots. The runner locks one block at a time to share the CPU with
other experiments using the same lock. The output directory must have no
existing trial CSVs.

```sh
d=ai/inference/experiments/algorithms/compiler/snapshot
out=tmp/compile-study/snapshot
pkg=ai.inference.experiments.algorithms.compiler.snapshot
g++ -std=c++20 -O3 -Wall -Wextra "$d/write.cpp" -o "$out/compile"
rustc -D warnings -O "$d/read.rs" -o "$out/native"
.venv/bin/python -m "$pkg.check" "$out"
taskset -c 7 timeout 480s prlimit --as=3221225472 -- .venv/bin/python -m "$pkg.measure" "$out" "$out/records" /tmp/axioms-compiler-bench.lock
.venv/bin/python -m "$pkg.report" "$out/records"
"$out/native" "$out/trial-words-search.space" cat dog man
```

Run
`.venv/bin/python -m ai.inference.experiments.algorithms.compiler.snapshot.report`
without a directory to summarize the checked-in measurements. The
[additional correctness check](check.py) enumerates every ordered triple of
distinct Entities on 40 small consistent inputs for each of four compiler
settings. It covers repeated decisions, escaped labels, sense aliases, ties,
missing pairs, cycles and fallback when a row exceeds the budget.

The prototype assumes trusted, immutable files and one CSV record per line with
the word file's column order. It uses 32-bit indices inside sections. It omits
production features such as a source digest and atomic replacement. It cannot
build a general complete million-Entity graph. See
[complete rank indexes](../dense/) for the separate storage design.
