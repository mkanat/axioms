# Testing algorithms for Similarity questions

These are the measurements and implementation details for
[Choosing Which Similarity Questions to Ask](README.md). Run the commands from
`ai/inference/heuristic/`. The input generator knows the Ordering. Each strategy
sees only the answers to the questions it asks.

## Closest Rank Heuristic

Run [heuristic.py](heuristic.py) with `python3 heuristic.py 4` or
`python3 heuristic.py 5` for exact enumeration. Each unforced comparison is
between incomparable classes of differences. Either strict order or a tie
extends the partial order consistently. Every branch is therefore feasible, and
every complete answer set follows exactly one path. Scores count known larger
differences minus known smaller differences, even when the two differences have
no Entity in common. Equal differences cancel. Break score ties by lexicographic
order of the two pairs of Entity indices.

| Entities | Answer sets | Mean questions | Fewest | Most |
| -------: | ----------: | -------------: | -----: | ---: |
|        4 |       3,147 |         7.9056 |      5 |   10 |
|        5 |  22,840,883 |        17.2590 |      9 |   24 |

The strategy takes 24 questions on 114 five-Entity answer sets. We can guarantee
23 with another strategy. First settle four Entities in at most ten questions,
as verified by [the exact search](../notes/minimax.py). Insert E into each of
the four sorted lists of three alternatives using at most two questions per
list. Then sort the four alternatives for E in at most five questions. Pair them
off, compare the larger members of the two pairs, then insert the remaining
smaller member into the resulting chain of three. Handle ties by keeping equal
members together. This gives $10 + 4 \times 2 + 5 = 23$. The exact optimum for
five Entities is undetermined here.

For each row below run `python3 heuristic.py N --samples T --seed 42`, then
repeat with `--levels 5`. The first model permutes distinct ranks uniformly. The
second independently assigns each difference one of five equally likely ranks.
Neither model samples uniformly over individual Similarity answer sets. Each run
checks the final inferred answers against the input ranks.

|  N | T per model | Questions | Mean with distinct ranks | Mean with five ranks |
| -: | ----------: | --------: | -----------------------: | -------------------: |
|  5 |       1,000 |        30 |                   19.061 |               15.155 |
|  6 |       1,000 |        60 |                   33.958 |               25.351 |
|  7 |       1,000 |       105 |                   54.027 |               38.281 |
|  8 |       1,000 |       168 |                   79.562 |               53.803 |
| 10 |       1,000 |       360 |                  148.628 |               92.656 |
| 15 |         100 |     1,365 |                   437.64 |               233.67 |
| 20 |         100 |     3,420 |                   909.89 |               432.95 |

## Reducing the work per question

The original Closest Rank strategy scans every pending question. Two new
implementations preserve its choices, including alphabetical tie-breaking.

- [incremental.py](incremental.py) keeps sorted lists and a heap of adjacent
  candidates. It replaces stale entries lazily and occasionally rebuilds the
  heap. It uses the same `Strategy(n).run(ask)` interface as the original.
- [closest_rank.cpp](closest_rank.cpp) caches the best candidate at each Entity,
  rescans only changed lists and updates scores by counting new bits.

### Why neighbors suffice

A known strict comparison strictly orders the scores. The smaller difference has
a superset of the known successors of the larger one and a subset of its
predecessors, with strict inclusion when counting reflexive relations. Known
equal differences have identical scores. At a given Entity, keep only the first
incident representative of each known equality class. This preserves the first
eligible pair in alphabetical order.

If two representatives have the same score, they form an unresolved pair. The
first two representatives of that score give the alphabetically first such pair.
Otherwise, consider two nonadjacent representatives in score order. If all
adjacent steps between them were settled, transitivity would settle the
endpoints. Some step must be unresolved, with a smaller score gap than the
endpoints. So only adjacent pairs need consideration.

### Cost of learning a comparison

Let $m$ be the number of differences and $K$ the number of new directed
relations in the transitive closure. Count a new equality in both directions.
Include comparisons of disjoint differences, even though these cannot be asked
directly. A relation from $a$ to $b$ can only connect a predecessor of $a$ to a
successor of $b$, counting each endpoint as its own predecessor and successor. A
predecessor already reaching $b$ cannot gain any successors. The same argument
holds in reverse. Both implementations skip those rows, so every changed row can
be charged to a new relation.

This makes the number of row updates proportional to $K$. Runtime still depends
on the width of each row. With $w$ bits per word, the Python version uses
$O(m/w + n + \log m)$ amortized work per changed row after initialization. The
C++ version also scans $n$ cached candidates each round and re-sorts changed
lists of at most $n-1$ items. Both retain $\Theta(m^2)$ bits for closure, or
$\Theta(n^4)$ bits. At $n = 200$ the two C++ matrices use about 99 MB.

A theoretical alternative for sparse changes is to store the graph of asked
comparisons alongside closure. Walk backward from $a$, pruning predecessors
already reaching $b$. For each remaining predecessor $x$, walk forward from $b$,
pruning nodes already reachable from $x$. Mark new reachability during the walk.
Every visited, unpruned predecessor learns at least $x \leq b$. Every unpruned
forward visit learns a new relation. Each difference shares an Entity with only
$2(n-2)$ others. With constant-time bit tests and visited markers this gives
$O(nK)$ discovery time after initialization. Process a tie as two insertions.
Balanced trees and indexed heaps could replace the lists to update candidates in
$O(K \log n)$. These are theoretical options, separate from the measured
implementations.

### Lower-memory strategy

[local_sort.py](local_sort.py) sorts each Entity's incident differences by merge
sort, merging equal groups. Its default mode uses previously completed rows.
When A compares AB and AC, B may already have compared AB to BC, and C may have
compared BC to AC. If these comparisons form a chain in either direction, infer
the answer. Otherwise ask. Each check takes constant time. Never compare
numerical ranks belonging to two different rows directly.

This takes $O(n^2 \log n)$ time including constant-cost answers and $O(n^2)$
words of storage. Two lookups in the same row answer any individual question.
The optional closure mode uses much more memory and has different costs.

### Reproducing the measurements

Run [benchmark.py](benchmark.py) in this directory with Python 3.12+ and a C++20
compiler. Omit the compilation step and the `--native` argument to compare only
the Python implementations.

```sh
g++ -std=c++20 -O3 -march=native closest_rank.cpp -o /tmp/closest_rank
python3 benchmark.py 30 --native /tmp/closest_rank
python3 benchmark.py 100 --native /tmp/closest_rank
python3 benchmark.py 100 --levels 5 --native /tmp/closest_rank
python3 benchmark.py 1000
```

Single runs on a Ryzen 9 9950X with Python 3.14, seed 42, distinct ranks. Each
cell gives questions asked and elapsed seconds. Timings include setup and
inexpensive simulated answers. They exclude generating the ranks, process
startup and verifying the results. Dashes indicate omitted runs.

| Entities | Original Python | Incremental Python | C++ Closest Rank | Python row sort with reuse |
| -------: | --------------: | -----------------: | ---------------: | -------------------------: |
|       30 |   2,436 / 1.226 |      2,436 / 0.111 |   2,436 / 0.0043 |             2,948 / 0.0013 |
|       50 |               — |      8,367 / 0.986 |    8,367 / 0.042 |            10,102 / 0.0049 |
|      100 |               — |     40,368 / 18.78 |    40,368 / 0.85 |             50,336 / 0.021 |
|      200 |               — |                  — |   185,088 / 26.0 |            241,930 / 0.083 |
|      500 |               — |                  — |                — |           1,840,369 / 0.71 |
|    1,000 |               — |                  — |                — |           8,368,395 / 3.73 |

For 100 Entities the C++ run saved 9,968 questions relative to the default row
sort at about 0.83 seconds extra computation. With fixed sequential answer
costs, the break-even point in this sample was about 83 microseconds per answer.
The crossover depends on hardware, the input and implementation language. The
benchmark skips the original above 30 and the incremental Python and full
closure row sort above 50.

## Parallel batches of Similarity questions

[batched_rank.py](batched_rank.py) runs randomized three-way quicksort across
all Entities simultaneously. In each unresolved group, compare each alternative
except the pivot to that group's pivot. Transitivity orders the three groups.
The middle group is finished. Split the other two groups in the next batch. A
row's rank for B counts the alternatives strictly closer to the row's Entity
than B is. Comparing two ranks in the same row gives the original ternary
answer.

There are at most $n(n-2)$ questions per batch. With at most $k$ distinct
difference sizes in any row, at most $k$ rounds suffice, since each pivot
removes a whole level along each path. For arbitrary input, expected total
questions are $O(n^2 \log n)$ with randomized pivots, and the worst case is
$O(n^3)$. The implementation uses $O(n^2)$ tensor storage. Each batch needs its
answers before constructing the next one. GPU compaction via nonzero also
requires synchronization. This strategy does not preserve the sequential Closest
Rank choices.

The `inference` dependency group installs a CPU build of PyTorch. To use a GPU,
run the script in an environment with a CUDA build instead. Examples from this
directory:

```sh
uv run --group inference python batched_rank.py 100 1000 2000 --model strict
uv run --group inference python batched_rank.py 100 1000 2000 --model five
ONEDNN_VERBOSE=1 uv run --group inference python batched_rank.py 100 1000 2000 --model features
python3 batched_rank.py 1000 --device cuda
```

CPU samples with PyTorch 2.15.0+cpu, Ryzen 9 9950X, eight threads, seed 42.
Includes simulated answers, excludes generating inputs and checking the results.
All ranks were verified. GPU execution has not been measured.

| Entities | Differences | Questions asked | Batches | Seconds |
| -------: | ----------- | --------------: | ------: | ------: |
|    1,000 | Distinct    |      10,978,366 |      28 |   0.395 |
|    1,000 | Five sizes  |       2,467,862 |       5 |   0.074 |
|    2,000 | Distinct    |      49,446,792 |      33 |   2.093 |
|    2,000 | Five sizes  |       9,889,070 |       5 |   0.361 |

For the 100-Entity comparison in the [strategy guide](README.md), we used the
same input as `benchmark.py`. Its Python random generator and PyTorch's
generator produce different permutations even with the same seed. To repeat the
batched measurement on that exact input, run this from the same directory with
`uv run --group inference python`.

```python
from random import Random
from time import perf_counter

import torch
from batched_rank import direct_ranks, infer

torch.set_num_threads(8)
i, j = torch.triu_indices(100, 100, 1)
d = torch.full((100, 100), 4950, dtype=torch.long)
d[i, j] = d[j, i] = torch.tensor(Random(42).sample(range(4950), 4950))


def ask(a, b, c):
    return (d[a, b] - d[a, c]).sign()


start = perf_counter()
ranks, questions, rounds = infer(100, ask, "cpu", 43)
print(perf_counter() - start, questions, rounds)
assert torch.equal(ranks, direct_ranks(d))
```

The optional feature model is a separate input assumption. It computes pairwise
scores from 128 coordinates of $\pm 1$ by a BF16 matrix product. Every sum fits
exactly, and the result matched FP32. The oneDNN log confirmed AVX-512 BF16
execution. At 2,000 Entities this product took 0.72 ms and direct numerical
ranking took 29.8 ms. These timings omit feature generation, conversion of
scores to distances and verification. If the scores are available, use direct
sorting. The comparison-only solver uses integer ranks, receives only
comparisons, and does not require numerical features. General BF16 features
could change ties.
