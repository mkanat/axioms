# Which Similarity algorithms run fastest on the integrated GPU?

_Written by GPT-6.3 Astra under the direction of Max Kanat-Alexander._

On the Radeon graphics integrated into this Ryzen 9 9950X, **bitonic sorting won
with distinct differences**. With only five difference sizes, **three-way
partitioning won from 512 Entities upward**. At 256 Entities the two took almost
exactly the same time on the five-size inputs.

These results assume each comparison is cheap and can run on the GPU. If a
person or an external service must answer, the number of questions and the
waiting time can outweigh everything measured here.

## The experiment

We used the actual Vulkan hardware adapter, identified as an integrated AMD GPU
(RADV RAPHAEL_MENDOCINO, PCI ID 1002:13c0, Mesa 26.3.2). The script rejects
software adapters. These measurements apply to this integrated GPU. We haven't
tested a discrete GPU.

The input is a symmetric matrix of 32-bit integers. Each row holds the
differences from one Entity to the others, plus a sentinel on the diagonal. The
[GPU kernels](../examples/gpu.wgsl) only copy and compare these scores. This
simulates a source of inexpensive answers already available in memory. Computing
the scores is outside the experiment. The required output is the number of
strictly closer alternatives for every entry, with -1 on the diagonal.

**Bitonic sorting.** One workgroup sorts each row. At each stage every
alternative has a comparison partner. The order of the positions to compare is
fixed. Which Entities occupy those positions depends on earlier answers. This
keeps the lanes doing similar work. We compare neighbors in the sorted order,
then propagate each tie group's starting position to its members. We tried both
a loop and a version that writes out a separate call for each stage before
compilation. Unrolling helped at smaller sizes and hurt at 2,048.

**Three-way partitioning.** One workgroup per row handles all the unfinished
groups in that row concurrently. Choose the lowest numbered member in each group
as the pivot. Count entries smaller than and tied with it using shared atomic
counters. This gives each member its new rank interval. Finish ties and
singletons, then repeat. With five sizes, five rounds always suffice. The fixed
pivot choice can perform poorly on ordered inputs.

**Direct counting.** Each alternative counts how many others come before it.
This uses one round but compares each pair in both directions. It needs no
sorting or intermediate rank intervals.

## Measurements

Each cell gives **GPU pass / wall time**, in milliseconds. The pass measures
just the GPU computation. Wall time starts before uploading the input and ends
once the host has read back the output. It includes command preparation,
submission and waiting. The host and integrated GPU share physical memory.

| Entities | Differences |         Bitonic | Unrolled bitonic | Three-way pivot |   Direct counting |
| -------: | ----------- | --------------: | ---------------: | --------------: | ----------------: |
|      256 | Distinct    |   0.145 / 0.283 |    0.136 / 0.264 |   0.327 / 0.454 |     0.494 / 0.626 |
|      512 | Distinct    |   0.703 / 0.943 |    0.666 / 0.901 |   1.512 / 1.760 |     3.923 / 4.182 |
|    1,024 | Distinct    |   3.395 / 4.212 |    3.216 / 3.943 |   7.348 / 8.073 |   31.322 / 32.132 |
|    2,048 | Distinct    | 17.520 / 21.148 |  19.610 / 23.009 | 36.395 / 39.959 | 250.815 / 258.485 |
|      256 | Five sizes  |   0.145 / 0.275 |    0.135 / 0.267 |   0.139 / 0.267 |     0.494 / 0.621 |
|      512 | Five sizes  |   0.703 / 0.929 |    0.666 / 0.884 |   0.568 / 0.788 |     3.923 / 4.163 |
|    1,024 | Five sizes  |   3.392 / 4.200 |    3.215 / 3.920 |   2.401 / 3.108 |   31.322 / 32.087 |
|    2,048 | Five sizes  | 18.124 / 21.432 |  19.025 / 22.797 | 10.932 / 14.627 | 251.503 / 258.089 |

At 2,048 Entities with distinct differences, bitonic sorting took about half the
wall time of partitioning while making almost three times as many comparisons.
This is one reason [question counts](../README.md) alone can be misleading on
real hardware.

| Method at 2,048 Entities      |   Comparisons | Logical rounds |
| ----------------------------- | ------------: | -------------: |
| Bitonic, either model         |   142,467,072 |             67 |
| Three-way pivot, distinct     |    52,039,508 |             33 |
| Three-way pivot, five sizes   |    10,406,156 |              5 |
| Direct counting, either model | 8,577,355,776 |              1 |

We count one logical comparison per pair of alternatives examined, including
repetitions, excluding self and sentinel operations. A three-way comparison can
take several machine instructions. Bitonic counts include a final round of
neighbor comparisons for ties. Direct counting examines 4,288,677,888 distinct
questions twice. All logical rounds run inside **one GPU dispatch** per matrix.
There is no round trip to the host for each stage.

## Reproduction

Run these commands from the repository root on a little-endian machine with a
hardware Vulkan adapter supporting timestamp queries. The largest case requires
workgroups of 1,024 lanes and at least 32,776 bytes of shared storage. Use
`--sizes 256 512` for smaller limits.

```sh
uv run --group inference python ai/inference/heuristic/examples/hardware_inputs.py /tmp/axioms-hw
uv run --no-project ai/inference/heuristic/examples/gpu.py /tmp/axioms-hw --runs 4
```

The [driver](../examples/gpu.py) uses inline dependencies including wgpu 0.33.0
and Vulkan bindings 1.3.275.1. It checks the adapter's Vulkan timestamp period
(10 ns per tick here). It converts raw pass timestamps to milliseconds. On this
device the direct counting pass at 2,048 took about 251 ms and the corresponding
wall time was about 258 ms.

The [shared inputs](../examples/hardware_inputs.py) use seeds 42, 43 and 44. We
warmed up once per method per input, rotated the four methods through all four
positions, and report separate pooled medians over twelve timed runs per cell.
Pivot counts and round depths are medians from a separate instrumented dispatch
on each input. We checked every timed output against independent CPU sorting.
Compilation, buffer allocation, input generation, verification and reading the
timing records are outside the wall time.
