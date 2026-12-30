# Constructing the graph of distance comparisons

**Group observed pairs by their smaller Entity identifier and sort within each
group.** This built the smallest graph index on both the repeated word input and
the shuffled connected input. It was also the fastest of the three methods on
those two inputs. A single very large row needs separate treatment.

The [experiment](compile.cpp) starts with an in-memory array of integer
decisions. It ends with the lookup from each observed pair to its group of equal
distances and the directed graph of distinct strict comparisons between groups.
For the row layout these structures contain as many bytes as sections 7 through
11 of the [experimental snapshot](../snapshot/FORMAT.md). Here the larger Entity
and its group number are stored side by side. The timings exclude label
processing, connected components for exact inference, precomputing reachability,
file access and queries.

## Construction methods

Each decision about three Entities gives two occurrences of unordered pairs.
Every identifier and offset here fits in 32 bits.

1. **Global sort.** Store the smaller Entity, larger Entity and occurrence
   number together. Sort by the pair and assign one identifier to each run of
   equal pairs. Keep a flat sorted array of unique pairs.
2. **Row sort.** Count occurrences by the smaller Entity and take prefix sums.
   These give the boundaries for scattering the larger Entity and occurrence
   number into rows. Sort each row by the larger Entity. Assign one identifier
   per distinct pair and compact the rows in place. Each final pair takes eight
   bytes, with four more bytes per row offset.
3. **Hash.** Assign the identifier when a pair is first encountered. Store both
   Entity numbers and the identifier in each slot, with linear probing on
   collisions. Allocate the next power of two above 1.25 times the number of
   occurrences. This bounds the load at 80% even if every occurrence is unique.
   Repeated pairs leave considerable unused space. A smaller hash table or an
   extra pass to count distinct pairs would change these costs.

For each method, keep the pair identifier at every occurrence. Merge ties using
union-find. Number the groups in order of first occurrence. Count and scatter
strict arrows into rows, order the groups topologically and reject cycles. Sort
and deduplicate destinations within each row, and replace each pair identifier
in the lookup table with its final group number.

For $n$ Entities, $p$ observed pairs, $g$ groups and $e$ distinct arrows, the
row layout takes $4(n+1)+8p+4(g+1)+4e$ bytes. Construction needs more space.
With $m$ decisions, the two occurrences per decision use $16m$ bytes while
sorting rows. Retaining their identifiers costs another $8m$ bytes. Check the
largest intermediate counts, including $2m$, before choosing integer widths for
a larger input.

After each timed run, look up every input pair. Check that each tie maps to the
same group and that each preference maps to an explicit arrow in the right
direction. Check counts and compare a 64-bit checksum over all group assignments
in occurrence order and all graph offsets and destinations. All methods share
the tie and graph code. These checks test their agreement and preservation of
the decisions.

## Inputs

| Input          |  Entities | Decisions |     Pairs |    Groups |    Arrows |
| -------------- | --------: | --------: | --------: | --------: | --------: |
| Words          |     6,119 |    34,691 |    30,206 |    27,161 |    31,646 |
| Repeated words | 1,003,516 | 5,689,324 | 4,953,784 | 4,454,404 | 5,189,944 |
| Connected      | 1,000,001 | 1,999,997 | 1,999,998 | 1,749,999 | 1,749,998 |
| Hub            | 1,000,001 |   999,999 | 1,000,000 | 1,000,000 |   999,999 |

The repeated words are 164 disjoint copies of the
[word input](../../selection/scale/) in copy order. The connected case links
consecutive distances in a chain, tying every fourth comparison. At each
interior subject with a second successor, add a preference for its successor
over its second successor. Permute the Entity identifiers and shuffle the
decisions. The hub gives Entity zero a strict ordering of a million alternatives
through adjacent comparisons in shuffled order. All shuffles use fixed seeds.

## Measurements

The two timing columns give medians over 16 runs. Each total includes the pair
index.

| Input          | Method      | Pair index (ms) | Total (ms) | Peak (MiB) | Output (MB) |
| -------------- | ----------- | --------------: | ---------: | ---------: | ----------: |
| Words          | Global sort |            2.72 |       3.44 |        6.4 |        0.60 |
| Words          | Row sort    |            1.10 |       1.82 |        6.2 |        0.50 |
| Words          | Hash        |            0.59 |       1.55 |        7.2 |        1.81 |
| Repeated words | Global sort |          461.47 |     586.56 |      426.7 |       98.02 |
| Repeated words | Row sort    |          197.80 |     323.22 |      387.0 |       82.22 |
| Repeated words | Hash        |          234.97 |     428.43 |      488.5 |      239.90 |
| Connected      | Global sort |          246.12 |     356.48 |      157.2 |       38.00 |
| Connected      | Row sort    |           53.02 |     161.45 |      145.7 |       34.00 |
| Connected      | Hash        |           95.00 |     215.81 |      207.5 |      114.66 |
| Hub            | Global sort |          104.09 |     144.51 |       83.8 |       20.00 |
| Hub            | Row sort    |           96.10 |     136.98 |       80.0 |       20.00 |
| Hub            | Hash        |           42.21 |      89.53 |      108.8 |       58.33 |

Time covers construction including converting occurrence identifiers to final
group numbers for verification. Peak is the largest Linux resident memory
reading through construction across the runs, including inputs, temporary arrays
and unused vector capacity. Output counts just the logical arrays to write,
including empty hash slots. It excludes the original decisions and the
occurrence identifiers.

On the repeated words, row sorting took 0.757 [0.728, 0.776] times as long as
hashing and won all 16 comparisons. On the shuffled connected record it took
0.738 [0.720, 0.866] times as long and won 15. The small word input favored
hashing at a row sort to hash ratio of 1.176 [1.030, 1.242]. The
[pair lookup study](../pairs/) also considers hash tables sized using the number
of unique pairs, packed identifiers and renumbering by degree. Its lookup
measurements address a separate cost after compilation.

In the hub, every pair lands in row zero. After seeing the cost of sorting this
row, we ran a [separate comparison](hub.csv). When a row contains at least as
many occurrences as there are Entities, mark its larger Entity numbers in a
temporary array of one four-byte entry per Entity. Scan the array to number the
distinct pairs in order, look up the identifiers of all occurrences and write
the compact sorted output. Release the temporary array before processing another
row.

This direct method took 48.95 ms and produced 20.00 MB of output, with a peak of
79.9 MiB. Hashing took 91.22 ms. Direct indexing won 11 of 12 comparisons. Both
methods slowed sharply in the last three blocks. The paired time ratio was 0.539
[0.452, 1.558], so the comparison is inconclusive after adjustment. Try direct
indexing on exceptionally large rows when the temporary array fits and check its
benefit on the actual degree distribution.

## Method and reproduction

The [runner](run.py) used a fresh process per measurement on a Ryzen 9 9950X
with GCC 16.2.1. It pinned the processes to logical CPU 7, with a 3 GiB address
space limit per process and 120 seconds per block. It serialized measurements
with other compiler experiments using a file lock. Other programs could be
active. Each of the 16 [main blocks](results.csv) shuffled the input order and
the three methods within each input. The follow-up used 12 new blocks. No
measurements were discarded.

Intervals are simultaneous 95% binomial intervals for median paired time ratios
with Bonferroni adjustment for 12 main contrasts and one exploratory follow-up.
They assume independent blocks. Background activity can correlate successive
runs. Repeated trials measure variation on these specific inputs. The hub test
leaves the best threshold for switching methods on other inputs open.

From the repository root, run the [analysis](analyze.py) on the saved trials.

```sh
.venv/bin/python -m ai.inference.experiments.algorithms.compiler.build.analyze
```

To collect fresh data, use Linux with an available CPU 7. The input generator
checks the word CSV digest. The benchmark consumes just its 34,691 decisions.

```sh
d=ai/inference/experiments/algorithms/compiler/build
out=$(mktemp -d)
.venv/bin/python -m ai.inference.experiments.algorithms.selection.scale.inputs "$HOME/projects/space-ai/space/words.csv" > "$out/input"
g++ -std=c++20 -O3 -march=native -Wall -Wextra "$d/compile.cpp" -o "$out/compile"
g++ -std=c++20 -O3 -march=native -Wall -Wextra -DDIRECT_ROW "$d/compile.cpp" -o "$out/hub"
.venv/bin/python "$d/run.py" "$out/compile" "$out/input" "$out/results.csv"
.venv/bin/python "$d/run.py" "$out/hub" "$out/input" "$out/hub.csv" hub
.venv/bin/python -m ai.inference.experiments.algorithms.compiler.build.analyze "$out"
```
