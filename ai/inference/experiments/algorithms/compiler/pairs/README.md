# Mapping observed Entity pairs to groups

A question about three individual Entities needs two lookups of unordered pairs.
Each lookup returns the group of equal distances containing that pair, or zero
when the pair never occurred. The same operation can locate a term in a
Collection comparison. This experiment measures only the lookup, before
searching for paths or testing matches.

## Layouts

All six [file layouts](pairs.cpp) use the same assigned group numbers. Each
index stores an unordered pair once. Readers order its two identifiers before
looking it up.

- **CSR** uses compressed sparse rows. The smaller Entity number selects a row.
  A sorted row holds the other Entity number and the group in eight bytes per
  pair. Four-byte offsets locate the rows. Use wider offsets when there are more
  than 4,294,967,295 pairs.
- **Degree** uses the same layout but numbers Entities in order of increasing
  count of distinct neighbors. Each row therefore belongs to the endpoint with
  fewer neighbors, breaking ties by original ID. A hub with a million neighbors
  of low degree can end up with an empty row. The compiler assigns these numbers
  once. The test includes counting, sorting and remapping pairs during
  construction. It assumes the label index already returns the assigned IDs at
  query time.
- **Buckets** uses sorted rows of a similar size without renumbering any Entity.
  Combine two 26-bit numbers and multiply by an odd integer modulo $2^{52}$. The
  upper 20 bits choose a row. The lower 32 bits and group go in that row.
  Together the row and stored bits identify the entire pair.
- **Wide** is a linear probing hash table. Each slot holds two 32-bit Entity
  numbers and a 32-bit group. **Packed** stores the same information in a single
  64-bit word using 20, 20 and 24 bits respectively. Both tables use 8,388,608
  slots, about 59–60% occupied.
- **Flat** sorts packed words and looks up each pair by binary search.

The two 20-bit formats have room for 1,048,576 Entities and 16,777,215 nonzero
groups. A compiler must check both counts before choosing them. The 32-bit
layouts can accommodate larger inputs by extending the offsets or changing the
hash table capacity where needed.

## Results

**For a compact index, assign Entity numbers in order of increasing degree and
store sorted rows.** This uses the same space as the original numbering and
avoids long rows for hubs. With the original numbering the Python reader took a
median 2.47 [2.38, 2.53] times as long per observed pair on the hub input. The
original numbering was faster for misses on both inputs.

If most requests concern observed pairs and space permits, try the wide hash
table. It saved about 78 ns per observed pair in Python on repeated words and 98
ns on hubs. It also used more than twice as much space. For a single lookup on a
new mapping the median Python difference between these two layouts was under two
microseconds on each input.

### Repeated word data

All times are medians. Build times are for the C++ index alone. First hit
includes opening the file and mapping it. Paired numbers give nanoseconds per
hit and per miss in separate batches.

| Layout  | File (MB) | Build (ms) | C++ first hit (μs) | Python first hit (μs) | C++ hit / miss (ns) | Python hit / miss (ns) |
| ------- | --------: | ---------: | -----------------: | --------------------: | ------------------: | ---------------------: |
| CSR     |     43.64 |       72.2 |               11.7 |                  13.1 |         57.0 / 25.5 |          468.4 / 266.9 |
| Degree  |     43.64 |      125.7 |               12.4 |                  13.6 |         42.4 / 32.4 |          414.0 / 344.0 |
| Buckets |     43.82 |       55.9 |               13.5 |                  14.1 |         44.1 / 45.1 |          504.1 / 466.0 |
| Wide    |    100.66 |      104.7 |               10.0 |                  11.8 |         19.7 / 44.7 |          335.7 / 406.8 |
| Packed  |     67.11 |       87.9 |               10.4 |                  12.1 |         17.6 / 45.6 |          319.5 / 408.2 |
| Flat    |     39.63 |      266.4 |               18.2 |                  19.8 |       163.2 / 128.9 |         1102.0 / 920.9 |

### Four hubs and a ring

| Layout  | File (MB) | Build (ms) | C++ first hit (μs) | Python first hit (μs) | C++ hit / miss (ns) | Python hit / miss (ns) |
| ------- | --------: | ---------: | -----------------: | --------------------: | ------------------: | ---------------------: |
| CSR     |     44.15 |      203.9 |               16.7 |                  18.5 |        141.8 / 23.5 |          964.1 / 289.2 |
| Degree  |     44.15 |      125.4 |               11.6 |                  13.4 |         34.7 / 28.2 |          390.7 / 347.3 |
| Buckets |     44.33 |       54.3 |               12.2 |                  13.8 |         43.6 / 42.7 |          494.2 / 458.3 |
| Wide    |    100.66 |       72.9 |               10.6 |                  11.6 |         13.2 / 25.8 |          293.1 / 331.3 |
| Packed  |     67.11 |       83.8 |                9.6 |                  11.9 |         19.9 / 53.7 |          426.4 / 879.0 |
| Flat    |     40.14 |      262.9 |               18.3 |                  19.7 |        168.7 / 99.6 |         1054.2 / 809.6 |

The packed hash table had the lowest median lookup time for observed word pairs
in both readers. On hubs, its Python miss time was 2.50 [2.46, 2.60] times that
of degree ordering. The two hash tables use different integer keys with the same
multiplier. Their probe patterns depend on the keys, so packing the values alone
cannot explain this difference.

## Method

We tested 1,003,516 Entities on two inputs. The word input assigns distinct IDs
to 164 copies of the [same word graph](../../selection/scale/), with 4,953,784
pairs and 4,454,404 groups. The hub input has four low-numbered Entities paired
with every other non-hub Entity, plus a ring through all non-hubs. Each of the
5,017,560 pairs gets a distinct group. This second input stresses skew in the
pair index. It has no reachability workload.

The [builder](pairs.cpp) shuffles the distinct pairs before measuring
construction. File writing, preparing source pairs and computing the original
group numbers are outside the timer. We discard one warm-up and take six build
repetitions and 40 lookup blocks per input. Layout order is shuffled within
blocks. The native reader checks each stored pair on each layout before timing.

Within a block all layouts get the same logical pairs. Each native batch has
32,768 random observed pairs or 32,768 random absent pairs. For absent pairs we
use distinct copies on words and unrelated non-hubs on the ring. The
[Python reader](reader.py) uses the first 4,096 of each set. We check every
returned group, including misses and reversed inputs.

Each block measures opening a file, mapping it read-only and looking up one
observed pair. The process is already running and the operating system has the
files in its page cache. Before measuring batches we touch every page. Batch
times include writing results. No Python dictionary of stored pairs is
reconstructed. These timings exclude process startup, parsing words, mapping
labels to identifiers and the rest of inference.

We used GCC 16.2.1 and CPython 3.15.0rc3 on Linux, pinned to logical CPU 7 of a
Ryzen 9 9950X. We ran one experiment at a time with a 3 GiB address space limit.
The machine was shared with other work. The [analysis](analyze.py) compares each
method with degree ordering using medians of paired time ratios and simultaneous
95% binomial intervals. Bonferroni adjustment covers five comparisons, three
lookup measures, two inputs and two readers, or 60 contrasts. These intervals
assume independent blocks and describe timings on the fixed inputs. The six
build repetitions are descriptive only.

## Reproduction

Summarize [native words](words.csv), [native hubs](hubs.csv),
[Python words](words_python.csv) and [Python hubs](hubs_python.csv) from the
repository root.

```bash
.venv/bin/python -m ai.inference.experiments.algorithms.compiler.pairs.analyze
```

To repeat the runs, use a little-endian Linux machine with at least 1 GB of
temporary disk space. Adjust the CPU number and Python paths to the machine.

```bash
set -e
d="$PWD/ai/inference/experiments/algorithms/compiler/pairs"
out=$(mktemp -d)
locked=(flock /tmp/axioms-compiler-bench.lock taskset -c 7 timeout 35s prlimit --as=3221225472 --)
"${locked[@]}" .venv/bin/python -m ai.inference.experiments.algorithms.selection.scale.inputs "$HOME/projects/space-ai/space/words.csv" > "$out/input"
"${locked[@]}" g++ -std=c++20 -Wall -Wextra -O3 -march=native "$d/pairs.cpp" -o "$out/run"
for s in words hubs; do
  mkdir "$out/$s"
  (cd "$out/$s" && "${locked[@]}" ../run "$s" < ../input > "../$s.csv")
  "${locked[@]}" "$HOME/projects/space-ai/.venv/bin/python" -B "$d/reader.py" "$out/$s" > "$out/${s}_python.csv"
done
.venv/bin/python -m ai.inference.experiments.algorithms.compiler.pairs.analyze "$out"
```
