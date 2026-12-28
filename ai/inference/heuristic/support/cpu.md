# Which algorithm works best on a CPU?

_Written by GPT-6.3 Astra under the direction of Max Kanat-Alexander._

**When answers are cheap and local, try three-way quicksort and use direct
comparisons to finish small groups.** On the Ryzen 9 9950X, a group of sixteen
alternatives fits in one AVX-512 vector. For 1,024 Entities with distinct
differences, switching to direct comparisons at that point more than halved the
time. If asking a question is expensive, merge sort with reuse asks fewer
questions than either version.

## What the CPU actually does

We used the same [C++ implementation](../examples/cpu.cpp) and input format for
all five methods. The input is an in-memory table of simulated differences. The
code uses the answers to comparisons only. Numerical distances never become rank
estimates or bucket indices. This models cheap local comparisons that can be
evaluated in parallel. It does not include waiting for people, a network or a
model to answer.

We assign whole lists to threads. Within a list, we tried five approaches.

- **Direct.** For each alternative, count how many other alternatives come
  before it. The compiler can compare many entries at once. Repeating the same
  comparison in reverse avoids coordinating writes to different counts.
- **Merge.** Merge sorted lists, linking equal entries into groups. Each
  comparison uses just one member of each group.
- **Reuse.** Before comparing $AB$ and $AC$ during a merge, see if the lists for
  $B$ and $C$ already settle the answer through $BC$. We process 32 lists at a
  time and read only finished lists from earlier blocks. This lets several
  threads sort lists concurrently without races.
- **Pivot.** Split an unfinished group into three by comparing each member with
  the first one in label order. Sixteen comparisons at a time produce masks
  identifying smaller, equal and larger differences. Write the tied members'
  final rank, then sort each outer group. We preserve label order when
  splitting.
- **Hybrid.** As in Pivot, but switch to Direct within groups of size 16 or
  less. Load the group's comparisons into one vector operation per member, count
  the smaller ones, then add the number of entries preceding that group.

With the two random input models here, labels give a random initial order
relative to the differences. With sorted labels the first pivot can repeatedly
be an extreme. For arbitrary inputs shuffle the labels first, or use merge sort
when a worst-case bound matters. We timed the fixed label order.

## How long did it take?

Median milliseconds with eight physical cores. Each run produces every rank,
including ties. The rank is the number of strictly closer alternatives on the
same list.

| Differences | Entities | Direct |  Merge |  Reuse |  Pivot | Hybrid |
| ----------- | -------: | -----: | -----: | -----: | -----: | -----: |
| Distinct    |      256 |  0.063 |  0.416 |  0.492 |  0.167 |  0.069 |
| Distinct    |      512 |  0.451 |  1.876 |  2.204 |  0.693 |  0.308 |
| Distinct    |    1,024 |  3.569 |  8.254 |  9.971 |  2.820 |  1.299 |
| Distinct    |    2,048 | 31.509 | 37.499 | 44.721 | 12.449 |  6.160 |
| Five sizes  |      256 |  0.062 |  0.180 |  0.247 |  0.023 |  0.022 |
| Five sizes  |      512 |  0.452 |  0.748 |  1.013 |  0.082 |  0.082 |
| Five sizes  |    1,024 |  3.318 |  2.912 |  4.111 |  0.322 |  0.322 |
| Five sizes  |    2,048 | 31.222 | 11.869 | 16.684 |  1.615 |  1.589 |

Direct was competitive on small lists with distinct differences. It does roughly
eight times as much work each time the size doubles. When differences have only
five sizes, each pivot finishes a whole rank, and no branch can require more
than five pivots. At this scale, the groups usually finish before the hybrid
switches to direct comparisons.

### How many threads?

Median milliseconds for Hybrid. The machine has sixteen physical cores, with two
hardware threads per core.

| Differences | Entities | 1 thread | 8 threads | 16 threads | 32 threads |
| ----------- | -------: | -------: | --------: | ---------: | ---------: |
| Distinct    |    1,024 |    6.371 |     1.299 |      0.704 |      0.449 |
| Distinct    |    2,048 |   30.251 |     6.160 |      3.051 |      2.530 |
| Five sizes  |    1,024 |    1.544 |     0.322 |      0.179 |      0.125 |
| Five sizes  |    2,048 |    7.753 |     1.589 |      0.818 |      2.813 |

I'd start with one thread per physical core. Using all 32 hardware threads
helped on some inputs but was erratic. At 2,048 Entities those runs spanned 1.65
to 6.65 ms with distinct differences and 0.44 to 4.85 ms with five sizes. These
are elapsed times on a shared machine. A small timing difference alone is weak
evidence.

## How much did we ask?

Direct performs two directed tests per distinct question. To rank an entire list
of $m$ alternatives, it performs $m(m-1)$ tests covering $m(m-1)/2$ different
questions. We exclude self comparisons and the sentinel for the Entity's own
entry. The vectorized loop includes these harmless lanes. Hybrid does the same
double work within its small groups. Pivot comparisons are counted once per pair
even when two SIMD masks encode the ternary answer.

Median counts for 1,024 Entities. The first column for each model counts
distinct questions actually evaluated. The second counts tests, including
reversals. Inferred answers cost no tests.

| Method | Distinct ranks, questions |         Tests | Five sizes, questions |         Tests |
| ------ | ------------------------: | ------------: | --------------------: | ------------: |
| Direct |               535,299,072 | 1,070,598,144 |           535,299,072 | 1,070,598,144 |
| Merge  |                 9,152,137 |     9,152,137 |             2,146,337 |     2,146,337 |
| Reuse  |                 8,816,791 |     8,816,791 |             1,762,027 |     1,762,027 |
| Pivot  |                11,570,413 |    11,570,413 |             2,594,009 |     2,594,009 |
| Hybrid |                13,912,863 |    18,575,391 |             2,594,009 |     2,594,009 |

The hybrid evaluates more questions than the pure pivot algorithm with distinct
differences. It finishes small groups without further partitioning or branching
on individual outcomes. This tradeoff makes sense for inexpensive SIMD
operations. If each test makes a separate request to an external service, the
extra work can easily outweigh these millisecond savings.

## Reproducing the measurements

From the repository root on a machine with AVX-512F, GCC and OpenMP, run

```sh
uv run --group inference python ai/inference/heuristic/examples/hardware_inputs.py /tmp/axioms-hw
cd ai/inference/heuristic/examples
g++ -O3 -march=native -std=c++20 -fopenmp cpu.cpp -o /tmp/ax-cpu
for t in 8 16 32 1; do
    for n in 256 512 1024 2048; do
        if (( t > 8 && n < 1024 )); then continue; fi
        OMP_NUM_THREADS=$t OMP_PROC_BIND=true taskset -c 0-$((t-1)) \
            /tmp/ax-cpu "$n" 5 /tmp/axioms-hw/"$n"-{five,strict}-4{2,3,4}.bin \
            > /tmp/ax-cpu-"$t"-"$n".csv
    done
done
```

Use Bash for the loop. This host has physical cores 0 through 15 and their
siblings 16 through 31. Adjust affinity on other machines. We used GCC 16.2.1.
The [input generator](../examples/hardware_inputs.py) makes symmetric matrices
of 32-bit integers with the largest signed value on the diagonal. Each output
has $-1$ on the diagonal. We check every entry against sorted lower bounds after
every run. The clock includes thread-local scratch allocation, question
selection, simulated comparisons and rank output. It excludes allocating the
reusable input and output matrices, loading files and verification.

Each CSV records one timed run per line. There is one untimed warmup per method
and input. The order rotates over five timed runs per input. Take the median of
the 15 observations per model, method, size and thread count across seeds 42, 43
and 44. The column named `questions` counts tests by default. To count distinct
questions instead, rerun with

```sh
g++ -O3 -march=native -std=c++20 -fopenmp -DDISTINCT_QUESTIONS cpu.cpp -o /tmp/ax-count
OMP_NUM_THREADS=1 taskset -c 0 /tmp/ax-count 1024 1 /tmp/axioms-hw/1024-{five,strict}-4{2,3,4}.bin
```
