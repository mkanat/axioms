# Selecting decisions for exact inference in a compiled Universe

**Store a component number for each Entity and the decision rows for each
component.** For a fixed file of individual Entity decisions, this retrieves
exactly the rows retained by Space AI's
[connected decision filter](https://github.com/mkanat/space-ai/blob/f2d6e7a/space/inference/exact.py#L47).
On 164 copies of the word data, indexing the components took 4.23 MB. Storing
all the decisions incident to each Entity took 72.29 MB.

This filter runs when graph and matching methods need help. A component here
connects Entities that occur together in a decision. The graph for ordering
distances connects **pairs** of Entities. Its components can be much smaller.
The filter can include decisions that have no influence on the final answer.

## Compiler and query operations

1. Use a disjoint-set forest to join the three Entities in each decision. Assign
   consecutive numbers to the components. Record the component number of each
   Entity and counts of Entities and decisions per component.
2. Process decisions in input order. Within each component, count contiguous
   runs of row numbers. Store either the individual row numbers or the start and
   length of each run, whichever takes fewer integers. Keep a four-integer
   header per component with its offset, two counts and number of runs (zero for
   explicit row numbers).
3. Simplify the question, expand its squared distance difference and look up
   each distinct component of the remaining Entities. Sum the counts **before
   allocating solver inputs**. For an oversized problem, choose another
   applicable method or report that the calculation is unfinished.
4. Merge the selected lists in source order. Expand only those decisions. The
   existing exact filter can still run on the subset.

For individual decisions, all three Entities remain in the squared distance
difference. Each time the existing filter includes a decision, it adds the other
Entities in that decision. Repeating this operation visits exactly the
components touched by the simplified question. If a future record includes
Collection decisions, use the Entities remaining **after cancellation** in each
expanded decision for this index. Rebuild the index when the record changes. A
new decision can join old components.

## The original word data

There were 44 components in 6,119 Entities and 34,691 decisions. One contained
5,943 Entities and 34,419 decisions. The other 43 each had at most 13 Entities.
Twenty had three Entities and two decisions each.

[The compatibility check](verify.py) compared Space AI's full filter with the
same filter on the selected rows, including order and the constrained Entity
set. All five calls from the word demo needed two decisions each. Directly
asking the filter for the Entities in `cat dog man` returned 34,419 decisions.
Substituting `ice cold` for `man` returned 34,421. The direct checks tested
selection only. An ordinary individual question on word decisions uses graph
inference.

The largest component alone would give the current exact solver 17,656,653 pairs
of distinct Entities before simplification by ties. A quick index lookup does
not make that calculation practical.

## Tests at 1,003,516 Entities

The [C++ benchmark](facts.cpp) builds three indexes on the same integer triples.

- **Traversal** uses compressed sparse rows (CSR) from Entities to decisions, a
  stack, visit stamps and a bitmap of selected decisions.
- **Lists** stores explicit row numbers per component.
- **Compact** chooses ranges or individual row numbers per component.

**Copies** uses 164 disjoint copies of the word data in sequence, making
5,689,324 rows. **Striped** puts the first row of all 164 copies together, then
all their second rows and so on. **Joined** starts with Copies and adds 7,215
ties. An anchor from the first component ties two Entities from each other
component. This gives one connected record with 5,696,539 rows. Selection uses
only membership, so the benchmark omits the answer field.

### Index size and construction

Times are median milliseconds to build an in-memory index from the integer
triples. Sizes in decimal MB count the index arrays alone, excluding inputs,
query scratch space and allocator overhead.

| Record  | Traversal MB | Lists MB | Compact MB | Traversal ms | Lists ms | Compact ms |
| ------- | -----------: | -------: | ---------: | -----------: | -------: | ---------: |
| Copies  |        72.29 |    26.89 |       4.23 |        34.67 |    25.64 |      25.09 |
| Striped |        72.29 |    26.89 |      26.89 |        55.09 |    35.16 |      35.44 |
| Joined  |        72.37 |    26.80 |       4.01 |        34.33 |    27.68 |      24.32 |

All indices and offsets fit in 32 bits for these records. Check both when
increasing the input size. The largest observed process peak was 231 MiB,
including the test data, reusable buffers and copies of results.

### Selection time

Each request supplies three distinct Entities. Tiny requests select one
two-decision component. Large requests select one copy's largest component.
Cross requests touch the largest components of two different copies. In Joined
every request selects the entire record.

Median microseconds per request include returning all the selected row numbers
in input order and copying them into an output buffer. The last column gives the
median paired ratio with a simultaneous 95% interval.

| Record  | Request | Rows returned | Traversal µs | Lists µs | Compact µs |     Traversal / Compact |
| ------- | ------- | ------------: | -----------: | -------: | ---------: | ----------------------: |
| Copies  | Tiny    |             2 |        0.062 |    0.015 |      0.011 |       5.44 [4.64, 6.66] |
| Copies  | Large   |        34,419 |       533.75 |     7.21 |      11.65 |    46.46 [43.29, 47.48] |
| Copies  | Cross   |        68,838 |     1,064.47 |    24.62 |      30.89 |    34.15 [33.17, 36.76] |
| Striped | Tiny    |             2 |        0.055 |    0.012 |      0.012 |       4.63 [4.36, 4.75] |
| Striped | Large   |        34,419 |       967.00 |     7.51 |       7.38 | 130.95 [126.26, 136.13] |
| Striped | Cross   |        68,838 |     1,859.13 |    35.69 |      35.22 |    52.94 [49.88, 54.66] |
| Joined  | Joined  |     5,696,539 |    86,426.90 | 4,925.98 |   2,704.85 |    31.83 [16.53, 32.84] |

Explicit lists can save time copying large sets of row numbers. In Copies, the
median paired list time was 0.63 [0.60, 0.68] times the compact time for Large.
The compact index saves about 22.65 MB. When only the two counts were needed,
the compact index took 8.0, 5.8 and 15.9 ns per request across the three records
in batches of 65,536. These are warm in-memory measurements. They exclude file
loading, parsing, Python object creation and solving.

## Reproduction

We ran one process per record using Linux, GCC 16.2.1, CPU 7, a 3 GiB address
space limit and a 120 second timeout. After a warm-up, each of 32 blocks
shuffled the methods and gave them the same fresh sample of requests. Batches
had 8,192 tiny requests, 16 each for Large and Cross, and one for Joined. All
three methods returned identical row sequences on every batch. Assertions also
checked the counts against the sizes derived from the base record.

The [analysis](analyze.py) uses binomial median intervals adjusted for 20
comparisons by Bonferroni (two comparisons for each of three builds and seven
selection workloads). Blocks are assumed independent. Background activity may
affect successive timings. These are measurements on three fixed records.

From the Axioms repository root, analyze the [saved trials](results.csv).

```sh
pkg=ai.inference.experiments.algorithms.compiler.facts
.venv/bin/python -m "$pkg.analyze"
```

To run the study again, use Space AI revision `f2d6e7a` with its own Python
environment for the compatibility check. The input generator checks the word
file digest and labels components independently by graph traversal.

```sh
set -e
pkg=ai.inference.experiments.algorithms.compiler.facts
d=ai/inference/experiments/algorithms/compiler/facts
space="$HOME/projects/space-ai"
out=$(mktemp -d)
.venv/bin/python -m "$pkg.inputs" "$space/space/words.csv" > "$out/inputs"
PYTHONPATH="$space" "$space/.venv/bin/python" -B "$d/verify.py" "$out/inputs"
g++ -std=c++20 -O3 -march=native -Wall -Wextra "$d/facts.cpp" -o "$out/facts"
for shape in copies striped joined; do
  taskset -c 7 timeout 120s prlimit --as=3221225472 -- "$out/facts" "$shape" 32 < "$out/inputs" > "$out/$shape.csv"
done
{ cat "$out/copies.csv"; tail -n +2 "$out/striped.csv"; tail -n +2 "$out/joined.csv"; } > "$out/results.csv"
.venv/bin/python -m "$pkg.analyze" "$out/results.csv"
```
