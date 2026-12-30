# Updating a compiled graph after the decisions change

For occasional edits, rebuild the snapshot and replace it atomically after
validation. Consider retaining unchanged components if edits are frequent and
most of the graph lies outside each edit. Use the **old weak components of the
distance graph** to estimate that fraction. Every comparison in this experiment
has the same subject, so a partition by shared Entities would put all the
decisions together.

## Changes in the word file

The [history check](history.py) compares seven actual versions of
[the Space AI word data](https://github.com/mkanat/space-ai/commits/646d783/space/words.csv).
It applies the current rule for an optional `[1]` suffix throughout and compares
all other labels literally. Each component is identified by its sorted multiset
of directed comparisons and ties, independent of input order. The last column
counts decisions belonging to an entire component unchanged from the preceding
version.

| Revision | Decisions | Distance components | Decisions in largest | In unchanged components |
| -------- | --------: | ------------------: | -------------------: | ----------------------: |
| f3cad03  |        78 |                   1 |                   78 |                       — |
| 39afb59  |        82 |                   3 |                   78 |                      78 |
| a4843ee  |       136 |                   3 |                  132 |                       4 |
| 11a8291  |     3,550 |                  44 |                1,755 |                       4 |
| 066ae65  |     3,732 |                  69 |                1,816 |                   1,795 |
| 7a36b59  |    34,691 |               3,222 |               16,726 |                   1,814 |
| 646d783  |    34,691 |               3,224 |               16,715 |                  16,141 |

The final two files have equal row counts. The sense-label change removed 556
comparisons and added 556 by this definition. Only 46.5% of the decisions were
in unchanged distance components. A label change can leave the graph
structurally identical and still require updating the label index. Identify the
input by its digest and record the compiler's label conventions. A loader using
a file by snapshot name alone should report the snapshot version. A loader
promising to use the current CSV must check freshness.

## Synthetic update samples and checks

One subject compares adjacent pairs among 1,048,576 alternatives. The
alternatives have stable integer identifiers. Every thirteenth comparison is a
tie. The other decisions favor the first alternative. Omitted decisions split
the ordered alternatives into either 1,024 components of size 1,024 or one small
component and one giant component of size 1,047,552.

Each edit starts from the same base snapshot. We reverse a preference, delete a
preference, append a new alternative with a preference, join two components with
a new preference, or change a tie to a preference. The last case requires
separating two pairs that previously shared one group.

The [compiler](updates.cpp) builds group assignments, directed adjacency lists
and a topological ordering for each component. A full rebuild processes every
component. A local rebuild copies a directory of references and replaces the
entire component containing the changed edge, or both components connected by a
new edge. It recomputes any splits and merges before returning the new
directory. For this workload the endpoints within each component occupy a
contiguous range, so a binary search finds the affected components. A general
graph would need an index and a traversal to identify new components.

Every trial compares **all** fields of both versions' compiled components. We
check the new answer, the old snapshot's answer, an unaffected question and a
longer comparison through the edit. The graph is a forest, so the test search
can omit visited marks.

## Measurements

| Edit               | 1,024 components, full (ms) | 1,024 components, local (ms) | Giant, full (ms) | Giant, local (ms) |
| ------------------ | --------------------------: | ---------------------------: | ---------------: | ----------------: |
| Reverse preference |                        4.25 |                       0.0069 |             6.20 |              6.13 |
| Delete             |                        4.26 |                       0.0074 |             5.21 |              6.19 |
| New alternative    |                        4.24 |                       0.0069 |             5.89 |              6.17 |
| Bridge             |                        4.28 |                       0.0113 |             6.19 |              6.15 |
| Split a tie        |                        4.27 |                       0.0071 |             7.19 |              5.86 |

With small components, the new arrays occupy about 15 kB for one component or 31
kB for two, against 15.81 MB for the entire graph. The local method won all five
comparisons. Edits affecting the giant component required at least 15.79 MB of
new arrays and showed no reliable speed advantage in either direction. All five
adjusted intervals for that graph include 1. Peak process memory was 40.5 MiB
for the small components and 69.2 MiB for the giant case.

Each figure is a median over 32 paired trials on logical CPU 7. Each block
shuffles the five edits, with randomized eligible positions where applicable.
Both methods receive a known change and an updated array of normalized decisions
in memory. We randomize method order, discard one warm-up block, time through
construction of the new directory and exclude correctness checks and
destruction. Both results and the base version remain in memory until checks
finish. The [analysis](report.py) reports the median of within-pair time ratios
and simultaneous 95% binomial intervals adjusted for ten comparisons, assuming
independent blocks. Timing noise and allocation order can affect the ratios.
Payload sizes count the 32-bit graph arrays and component start IDs only. They
exclude directories, source records, allocator overhead and workspace.

When the edit position is unknown, a separate pass over the two in-memory arrays
finds the first mismatch and verifies the suffix. The median time for this pass
ranged from 0.014 to 0.196 ms across the ten cases. Even that small scan can
cost more than rebuilding a single small component. Here each decision is just
one byte with implicit endpoints. Finding changes in two raw CSV files would
require considerably more work.

These are graph update costs for a controlled topology. We did not time CSV
parsing, label lookup, query caches, Collection inference, disk writes or atomic
publication. There is no assumption that a line number in a CSV is a stable
identifier. For a general CSV without an edit log, canonicalize sense labels,
normalize alternative order with the corresponding change of preference, and
compare decision multiplicities before deciding which parts to rebuild. Preserve
the source order separately if required. When IDs are reassigned globally,
rebuild any sections referring to those IDs. Do the same for the independent
index used to select decisions by shared Entities when those connections change.

## Reproduction

Run from the repository root. Keep assertions enabled.

```sh
d=ai/inference/experiments/algorithms/compiler/updates
o=$(mktemp -d)
g++ -O3 -march=native -std=c++20 -Wall -Wextra "$d/updates.cpp" -o "$o/edit"
head -1 "$d/results.csv" > "$o/results.csv"
for shape in many giant; do
  taskset -c 7 timeout 90s prlimit --as=3221225472 -- "$o/edit" "$shape" 32 >> "$o/results.csv"
done
```

Run
`.venv/bin/python -m ai.inference.experiments.algorithms.compiler.updates.report`
to summarize the [saved trials](results.csv). With the Space AI history
available locally, run
`.venv/bin/python "$d/history.py" "$HOME/projects/space-ai"` for the historical
comparison.
