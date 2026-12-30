# Rank indexes for a complete record of individual Entity decisions

When every individual Entity question has a forced answer, each query needs two
rank lookups and a comparison. Two representations suffice.

- **Pairs.** Keep one topological level per unordered pair in a triangular
  array. To compare A's distances to B and C, read levels AB and AC.
- **Rows.** Renumber the levels within each subject, starting at zero and
  preserving ties. Keep one row per subject. Both reads now use A's row.

Apply these methods only after checking consistency and completeness, as in
[Space AI's validator](https://github.com/mkanat/space-ai/blob/f2d6e7a/space/validate_words.py).
The validator combines ties and checks that the order of consecutive groups for
each subject follows from graph paths. In an incomplete record a topological
order can arbitrarily rank two incomparable distances. A new input revision
needs a new check.

Completeness for individual questions does not imply an ordering of disjoint
distances or determine all Collection answers. Keep the decisions and their
inference indexes for those questions. A numerical level cannot be used as a
measured distance.

## Capacity at one million Entities

For $n$ Entities, let $p=n(n-1)/2$. At $n=1{,}000{,}000$ there are
499,999,500,000 pairs. These are calculated table sizes, excluding labels,
decisions, proof information and construction memory.

| Representation                         | Bits per entry |             Bytes |
| -------------------------------------- | -------------: | ----------------: |
| One level per pair, up to $p$ levels   |             39 | 2,437,497,562,500 |
| One rank per subject and alternative   |             20 | 2,499,997,500,000 |
| One level per pair, at most 256 levels |              8 |   499,999,500,000 |
| One level per pair, at most two levels |              1 |    62,499,937,500 |

Use the actual level count for the bit width. Even if each Entity fits in a
32-bit identifier, the triangular index and bit offset here need 64-bit
arithmetic. At these sizes consider sharding the table on disk and caching hot
rows. Our resident timings below exclude page reads from disk.

**No general lossless representation can guarantee a small result.** To count
one family of complete answer sets, label the Entities from 0 through $n-1$. Put
distance $(i,j)$ with $i<j$ in block $i$. Order the blocks by $i$ and
independently permute the distances inside each block. Each resulting strict
distance order gives a consistent record (for example, apply the validator's
drawing construction using those ranks). Each different permutation changes at
least one answer with subject $i$. Thus a self-contained index must distinguish
at least $\prod_{k=1}^{n-1}k!$ sets of answers on the same labels. The
corresponding worst-case size in bytes, up to rounding, is

$$
\frac{1}{8}\sum_{k=1}^{n-1}(n-k)\log_2 k.
$$

This is about **1.11 TB** at one million Entities. The bound applies to the
worst case, even if every answer is forced and there are no ties. Particular
records can compress much further.

## Lookup experiments

These are **synthetic records** complete by construction. Start with symmetric
levels on all distances. In each subject's order it suffices to record every
adjacent comparison, including ties. The levels realize all such decisions. The
[benchmark](ranks.cpp) starts directly with those levels. It skips creating the
CSV, certifying completeness and compiling graph paths. The 6,119-Entity case
shares only its size with the word vocabulary.

The table gives decimal MB and median nanoseconds per question in resident
batches, including the two rank reads and emitting an answer mask. The random
batches draw three distinct Entities uniformly per question. The single-subject
batches use the same subject for all 65,536 questions and draw new alternatives
for each one.

| Input                      | Index          |    MB | Random subjects (ns) | One subject (ns) |
| -------------------------- | -------------- | ----: | -------------------: | ---------------: |
| 6,119, all levels distinct | Pairs, 32 bits | 74.87 |                30.25 |             4.06 |
|                            | Pairs, 25 bits | 58.49 |                44.66 |             5.39 |
|                            | Rows, 16 bits  | 74.87 |               157.90 |             1.69 |
|                            | Rows, 13 bits  | 60.83 |                40.00 |             1.44 |
| 8,192, 256 levels          | Pairs, 8 bits  | 33.55 |                21.58 |             3.99 |
|                            | Rows, 8 bits   | 67.10 |               132.28 |             1.43 |

For the strict input, the median ratio of 32-bit pair time to 13-bit row time
was 0.77 [0.69, 0.92] with random subjects and 2.46 [1.38, 4.36] with one
subject. The two layouts have different locality. Consider rows if the caller
can group questions by subject. When many ties reduce the number of global
levels, triangular storage can save more space.

## Exact compression by class

The structured examples give every Entity a class. Each pair of classes has a
single level for **all** distances between members. Include a diagonal entry for
distances between distinct members of the same class. All members retain
distinct Entity identifiers. The classes in this experiment are known at
generation time. A real compiler needs to verify the equivalence of each
proposed class before using this layout. Frequent ties alone do not suffice.

- For 8,192 Entities in 128 equal classes, direct 8-bit rows occupied 67.10 MB.
  The 7-bit class rows and 16-bit Entity-to-class map together used 30,728
  bytes. Random lookup took 1.53 ns per question in class rows compared with
  130.66 ns in direct rows. Both representations gave the same answers.
- For 1,048,576 Entities in 4,096 equal classes we constructed only the class
  indexes. A map plus 12-bit class rows used **27.26 MB**. A map plus 24-bit
  triangular class levels used 27.27 MB. Their respective times were 44.81 and
  48.29 ns for random subjects, and 9.86 and 14.25 ns for one subject. Neither
  ratio showed a clear difference after adjustment. These results apply to this
  special structure. We did not allocate a full million-by-million table.

## Measurement and reproduction

The [recorded batches](results.csv) ran on one Ryzen 9 9950X CPU core using GCC
16.2.1. For each combination of input and subject distribution, we ran one
warm-up block and 24 measured blocks. Each used fresh queries and shuffled the
order of methods. Every method in a block received the same input. The program
checked all 40,894,464 measured answer masks against the generating levels. Each
size counts the stored arrays, including eight padding bytes for unaligned
reads. Peak memory for the whole process, holding the competing layouts, the
source and the queries at once, was 340,424 KiB.

Large differences between random 16-bit and 13-bit row timings prompted a
[separate run with compiler vectorization disabled](scalar.csv). The same
ordering persisted. On the strict record, random subjects took 16.91 ns with
32-bit pairs, 96.17 ns with 16-bit rows and 20.43 ns with 13-bit rows. We did
not isolate the cause. Changes in machine load and code generation can affect
the absolute times. Compare layouts within each run.

The [report](report.py) computes simultaneous 95% intervals for paired median
ratios using binomial tails, adjusted across 72 comparisons by Bonferroni. The
intervals assume independent blocks and describe variation on these synthetic
inputs. The benchmark excludes certification, index construction, label lookup
and file I/O. The reported per-question costs measure throughput in a batch.

Run from the axioms root with a 3 GiB address space limit. The two commands to
print the reports also work on the retained CSVs.

```sh
d=ai/inference/experiments/algorithms/compiler/dense
o=$(mktemp -d)
g++ -O3 -Wall -Wextra -std=c++20 -march=native "$d/ranks.cpp" -o "$o/ranks"
taskset -c 7 timeout 110s prlimit --as=3221225472 -- "$o/ranks" > "$o/results.csv"
g++ -O3 -fno-tree-vectorize -Wall -Wextra -std=c++20 -march=native "$d/ranks.cpp" -o "$o/scalar"
taskset -c 7 timeout 110s prlimit --as=3221225472 -- "$o/scalar" > "$o/scalar.csv"
pkg=ai.inference.experiments.algorithms.compiler.dense
.venv/bin/python -m "$pkg.report" "$o/results.csv"
.venv/bin/python -m "$pkg.report" "$o/scalar.csv"
```
