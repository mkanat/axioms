# Comparing 32 IDs at once or answering 16 questions at once

For **large batches of individual Entity questions on the Space AI word
record**, use sparse rows with AVX-512 when the index can be reused. For **large
batches on our dense synthetic records**, use a packed Boolean matrix. Both
compute Transitive Closure. For **a single small word batch** the cost of
computing the closure favored Graph Search.

All three methods start with the [same C++ graph](../gpu/search/index.cpp). They
receive integer triples and return a three-bit mask per question, one bit for
each possible answer. The only input to the graph is the decisions.

## What can fit in a vector?

### Comparing IDs within a question

Take all the words ever compared to a particular subject. Put their IDs in a
row, 32 per block. Beside each ID store the group that represents the distance
from the subject to that word. Tied distances share a group.

Each ID occupies 16 bits, so a 512-bit register holds a whole block. For each
alternative, one comparison produces a mask of all positions where its ID
occurs. Take the position of the first set bit and look up the corresponding
group. Continue to the next block as needed.

If either pair is absent, all three answers remain possible. Equal groups force
a tie. Otherwise the graph numbering permits only one direction of reachability.
To test it, look for the higher group in the lower group's list of reachable
groups. A match forces a preference. A miss leaves all three answers possible.

On the word record, only 26 of 27,161 groups reach more than 32 others. The
[sparse index](rows.cpp) uses one vector comparison for the short lists and a
bit table for each of the 26 long ones. It builds those lists by traversing the
graph from each group. This prototype assumes distinct Entities in each
question, Entity IDs from 0 through 65,534, and at most 65,535 groups. Zero is
reserved for padding or an absent group.

### Answering several questions together

In the [matrix implementation](matrix.cpp) each bit in row $i$, column $j$
records whether $i$ reaches $j$ by a strict path. Build the rows in layers,
starting with groups with no outgoing arrows. Set each immediate successor's bit
and combine its row with the current row using bitwise OR. Workers can build
rows in the same layer at the same time. For fewer than 4,096 groups we use one
builder to avoid repeated synchronization.

Store the group for each pair of Entities in a separate table. Allocate a chunk
of 32 columns only when some pair in the chunk occurs. The query loop handles 16
independent triples together using 32-bit lanes. Look up the two groups for each
triple and read one bit of reachability. GCC reported 64-byte vectors for both
the OR loop and the query loop. These are integer comparisons and Boolean
operations. No floating-point matrix multiplication is needed.

## What did the vector instructions buy us?

We ran [four methods](measure.py) in shuffled order on one, four and sixteen
physical cores. Three share the same sparse index. Scalar disables vectorization
of the ID scans. Auto lets GCC optimize the same loops. AVX-512 explicitly asks
for a mask of all matching IDs. We checked the disassembly. GCC produced 512-bit
comparisons for both Auto and AVX-512, with different code around those
instructions.

The [first trial](results.csv) gives these median milliseconds for all 756,915
word questions with two observed pairs, reusing the index.

| Cores | Graph Search | Scalar |   Auto | AVX-512 |
| ----: | -----------: | -----: | -----: | ------: |
|     1 |       22.200 | 68.353 | 43.474 |  13.592 |
|     4 |        6.030 | 15.145 |  9.745 |   3.266 |
|    16 |        3.462 |  4.882 |  3.094 |   1.358 |

On 16 cores the median paired speedup of explicit AVX-512 was 3.11 [1.85, 4.84]
over Scalar and 2.24 [1.23, 3.13] over Auto. On the smaller two-step word batch,
one core took 0.035 ms with explicit AVX-512 and 0.094 ms with Search. Including
index construction, Search took 3.49 ms against 4.15 ms with AVX-512.

## What if we keep the worker count fixed?

Changing the size of the OpenMP team can cost more than answering a small batch.
We ran a [second experiment](fixed.py) with 16 query workers, fresh seeds and a
new contender, the packed matrix. The times include reading triples of Entity
IDs and producing all answer masks. The fresh times also charge the common graph
build and any extra index construction.

| Questions                    | Index  | Search (ms) | Sparse AVX-512 (ms) | Matrix (ms) |
| ---------------------------- | ------ | ----------: | ------------------: | ----------: |
| 3,000 words, two-step proofs | Fresh  |       2.394 |               3.825 |       8.933 |
| 65,536 words                 | Fresh  |       3.247 |               3.760 |       9.123 |
| 262,144 words                | Fresh  |       3.841 |               3.616 |      10.319 |
| 756,915 words                | Fresh  |       6.382 |               4.293 |      11.078 |
| 262,144 dense                | Fresh  |       5.157 |               5.250 |       0.873 |
| 3,000 words, two-step proofs | Reused |       0.166 |               0.104 |       0.071 |
| 65,536 words                 | Reused |       0.564 |               0.243 |       0.339 |
| 262,144 words                | Reused |       1.186 |               0.577 |       0.760 |
| 756,915 words                | Reused |       2.828 |               1.202 |       1.452 |
| 262,144 dense                | Reused |       4.289 |               0.551 |       0.130 |

On the full word batch with reuse, Search took 2.24 [1.62, 4.28] times as long
as sparse AVX-512. Sparse AVX-512 took 0.70 [0.58, 0.83] times as long as the
matrix. Including construction, the interval for Search divided by sparse
AVX-512 included one [0.99986, 1.684]. The evidence for that choice is weaker
when we only use the index once.

On 262,144 dense questions, the matrix beat Search by a factor of 24.08 [18.05,
32.44] with reuse and 4.08 [3.75, 4.87] including setup. The
[dense generator](../../cases.py) creates 96-Entity records where every
individual comparison is forced. A dense matrix is small at this size and a
traversal from each group can visit much of the graph.

## Measurement and reproduction

Each study used the [same seven workload generators](../gpu/search/measure.py)
as the initial GPU comparison. The [fixed-team data](fixed.csv) and the first
trial each cover 65,075,472 question occurrences per method and worker count.
Every answer mask agreed with the reference, including held-out questions where
a pair could be absent. The Space AI sample uses one fixed word record. The
questions are constructed batches.

Each experiment discarded a warm-up and used 48 paired blocks, shuffling
workloads and methods. Both charge the same measured graph time to each method
in a block. The first shares sparse construction across its three variants. The
second builds each additional index immediately before its query run. Allocation
of output arrays is timed. File reading, generating inputs, compilation,
validation and index destruction are excluded.

The [analysis](analyze.py) gives median times and medians of within-block
ratios. Brackets give simultaneous 95% binomial intervals for median ratios
under independent blocks, with Bonferroni correction over all 924 comparisons in
the first trial and 42 in the second. Different trials have different seeds,
scheduling and system load. Compare methods within the same trial.

We used a Ryzen 9 9950X, GCC 16.2.1 and OpenMP with sleeping workers. Run from
the repository root on an AVX-512BW machine. Adjust the CPU list to use one
hardware thread per physical core. The Python drivers reuse the GPU study's
generators and dependencies. No GPU is needed.

```bash
dir=ai/inference/experiments/algorithms/selection/vector
words="$HOME/projects/space-ai/space/words.csv"
out=$(mktemp -d)
g++ -std=c++20 -O3 -march=native -fPIC -shared -fopenmp "$dir/rows.cpp" -o "$out/rows.so"
g++ -std=c++20 -O3 -march=native -fPIC -shared -fopenmp "$dir/matrix.cpp" -o "$out/matrix.so"
export PYTHONPATH=. PYTHONHASHSEED=0 OMP_DYNAMIC=FALSE OMP_WAIT_POLICY=PASSIVE
export OMP_PROC_BIND=TRUE OMP_PLACES='{0}:16:1'
taskset -c 0-15 uv run --no-project "$dir/measure.py" "$out/rows.so" "$words" "$out/results.csv"
taskset -c 0-15 uv run --no-project "$dir/fixed.py" "$out/matrix.so" "$words" "$out/fixed.csv"
python3 "$dir/analyze.py" "$out/results.csv"
python3 "$dir/analyze.py" "$out/fixed.csv"
```

To check the saved results, use the same analysis commands with `out="$dir"` and
`PYTHONPATH=.`.
