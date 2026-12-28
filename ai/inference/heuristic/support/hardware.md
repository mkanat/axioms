# Choosing a ranking algorithm on a Ryzen CPU and a Radeon GPU

_Written by GPT-6.3 Astra under the direction of Max Kanat-Alexander._

We tested an AMD Ryzen 9 9950X and its integrated Radeon GPU. The choice depends
first on what the machine can actually do with a difference.

- If comparisons run locally and are cheap, measure the time to fill every rank
  on the target hardware. Start with [vectorized partitioning](cpu.md) on this
  CPU. On this [GPU](gpu.md), try a sorting network for distinct differences and
  three-way partitioning for frequent ties.
- If we have to send questions to someone else, the time to receive answers can
  dominate. We tested [matching](adaptive_batch.md) in native code to find out
  how much computation it costs to save those questions.
- If we have the numerical features, we may be able to calculate the ranks
  directly. The [BF16 experiment](bf16.md) starts from vectors of 128 signs. It
  uses more information than the comparison algorithms have.

## Comparing the CPU and GPU

For each size we generated three symmetric matrices of randomly permuted
distinct differences and three whose differences were independently drawn from
five equally likely values. A smaller entry means a closer match. Both devices
read exactly the same files. The algorithms may copy and compare entries, but
may only use the comparison results to decide the order. They cannot use a score
as an array index or assume a limit of five ranks.

Each output cell counts how many _other_ alternatives on the list are strictly
closer. The diagonal is $-1$. We checked every cell against direct sorting,
including tied positions. The comparison kernels can look up the inputs locally.
A batch sent over a network would have different costs.

### Time to return the rankings

Times are warmed medians in milliseconds. The CPU uses one or 16 physical cores.
GPU pass time measures work on the device. GPU wall time starts with a host
input, includes submission and data movement, and ends with the rankings back on
the host. It includes the overhead of our Python interface. Compare the wall
column to CPU time when the caller needs the result on the CPU. Neither side
includes file I/O, compilation or verification.

| Entities | Differences | CPU hybrid, 1 | CPU hybrid, 16 | GPU method       | GPU pass | GPU wall |
| -------: | ----------- | ------------: | -------------: | ---------------- | -------: | -------: |
|    1,024 | Distinct    |         6.371 |          0.704 | Unrolled bitonic |    3.216 |    3.943 |
|    2,048 | Distinct    |        30.251 |          3.051 | Bitonic          |   17.520 |   21.148 |
|    1,024 | Five sizes  |         1.544 |          0.179 | Pivot            |    2.401 |    3.108 |
|    2,048 | Five sizes  |         7.753 |          0.818 | Pivot            |   10.932 |   14.627 |

At both sizes the GPU sorting network beat one CPU core on distinct inputs, even
including transfers. With five sizes a single CPU core was faster. The 16-core
CPU beat the integrated GPU on both models, even comparing against the GPU pass
alone. These measurements say little about a discrete GPU. For smaller inputs
and the effects of simultaneous multithreading see the [CPU tables](cpu.md) and
[Vulkan measurements](gpu.md).

A useful control is to choose the same pivot on both machines. For 2,048
Entities with distinct differences, the pure pivot implementations both made a
median of 52,039,508 comparisons. The CPU hybrid does extra comparisons on
groups small enough to fit in a vector register. The GPU network does extra
comparisons to keep the work regular. Both can improve elapsed time.

### Does the order of the labels matter?

Place 512 Entities at the integers from 0 through 511. Use the absolute
difference between positions as the distance. First label them in order. Then
shuffle the labels without changing the distances between the Entities. The CPU
and GPU pivot implementations choose the first label in each group, so this
changes which questions they ask.

| Method               | In order, ms | Shuffled, ms |
| -------------------- | -----------: | -----------: |
| CPU hybrid           |        4.100 |        0.269 |
| CPU direct           |        0.447 |        0.448 |
| CPU merge            |        0.796 |        1.609 |
| GPU pivot            |       45.871 |        1.660 |
| GPU unrolled bitonic |        0.983 |        0.937 |

The pure pivot algorithm went from 44,607,745 comparisons in 510 logical rounds
to a median of 2,334,923 in 21 rounds. On an endpoint's list, the ordered labels
make each successive pivot the closest remaining alternative. A different
labeling alone can change the winning method.

**Randomize pivot priority if the input order may carry information.** A single
shared random permutation suffices to randomize the initial order on each list.
Keep the original identifiers for the output. Merge sort and sorting networks
give worst-case guarantees regardless of the labels.

We used eight physical CPU cores and GPU wall time for this test, with the same
timing protocols as the random experiments. The three seeds repeat the same
ordered input and give three different relabelings. Generating the relabeling
was outside the clock.

### Reproduction

Generate the shared inputs once, then follow the [CPU](cpu.md) and [GPU](gpu.md)
instructions. Run from the repository root.

```sh
uv run --group inference python ai/inference/heuristic/examples/hardware_inputs.py /tmp/axioms-hw
```

The [generator](../examples/hardware_inputs.py) uses NumPy's default generator
with seeds 42, 43 and 44 for each size and model. Files contain row-major
little-endian 32-bit signed integers with the maximum value on the diagonal. The
experiment uses NumPy 2.5.5. The [CPU program](../examples/cpu.cpp) and
[Vulkan driver](../examples/gpu.py) both reject incorrect rankings.

For the line test, after compiling the CPU program as in the
[CPU notes](cpu.md), run the following in Bash from the repository root.

```sh
uv run --group inference python ai/inference/heuristic/examples/hardware_inputs.py /tmp/axioms-hw --sizes 512 --line
OMP_NUM_THREADS=8 OMP_PROC_BIND=true taskset -c 0-7 /tmp/ax-cpu 512 5 /tmp/axioms-hw/512-{line,shuffled}-4{2,3,4}.bin
uv run --no-project ai/inference/heuristic/examples/gpu.py /tmp/axioms-hw --sizes 512 --models line shuffled
```

## When obtaining an answer is expensive

With 100 Entities we can afford to track all the inferences across lists. We
added two batch modes to the [C++ implementation](../examples/closest_rank.cpp).
Both use the [independence test](batch_closest.md). Uncapped batching accepts
every candidate that passes. Matching also requires that each known group of
equal differences be used at most once per round.

| Differences | Policy     | Questions | Rounds | CPU ms |
| ----------- | ---------- | --------: | -----: | -----: |
| Distinct    | Sequential |    39,885 | 39,885 |    867 |
| Distinct    | Uncapped   |    42,687 |     14 |    705 |
| Distinct    | Matching   |    38,098 |     23 |    366 |
| Five sizes  | Sequential |    12,064 | 12,064 |    218 |
| Five sizes  | Uncapped   |    12,893 |      6 |    421 |
| Five sizes  | Matching   |    10,856 |     19 |     71 |

Each column is a median across three inputs. We timed each input three times on
one CPU core and took the median per input first. The clock runs from strategy
setup to the final inference. It includes simulated answers and excludes process
startup, reading input and verification. The result here is the comparison
graph. The CPU and GPU tests above output integer ranks and use larger inputs,
so the two tables measure different tasks.

Matching used fewer questions and less CPU time than the other two policies on
these inputs. Uncapped batching waited fewer times. On the distinct input with
seed 42, matching took 397.6 ms for 38,098 questions in 23 rounds. Uncapped
batching took 704.9 ms for 42,850 questions in 14 rounds. With an extra cost of
$c$ milliseconds per question and $w$ milliseconds per round, uncapped batching
wins this comparison when

$$
9w > 307.3 + 4{,}752c.
$$

For example, if an entire batch costs the same regardless of its size, the
crossover is about 34 ms per round. This compares just these two choices on one
input. A pivot strategy may win over both. Matching can also lose badly on
[structured inputs](adaptive_batch.md).

These strategies store two reachability tables, and batching temporarily copies
them. Each table needs one bit for each ordered pair of differences. At 1,024
Entities, four such tables alone would need about 137 GB. This is why we
evaluated them on smaller problems.

### Reproducing the batch comparison

```sh
cd ai/inference/heuristic/examples
g++ -std=c++20 -O3 -march=native closest_rank.cpp -o /tmp/closest_rank
taskset -c 9 python3 batch_native.py /tmp/closest_rank
```

The [driver](../examples/batch_native.py) compares the questions and round
counts of the two batch modes with their Python counterparts on 96 small trials.
It then uses Python's random generator with seeds 42, 43 and 44 in each model.
The first distinct input matches the one in the [strategy guide](../README.md).
The C++ executable checks every legal comparison after each run.
