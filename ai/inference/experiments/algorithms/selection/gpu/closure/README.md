# Packed Transitive Closure on the integrated GPU

The integrated Radeon built the word table slightly faster. **One CPU core
answered queries against the finished table faster on all four workloads.** For
262,144 word questions with pair IDs already available the times were close,
1.014 ms on the CPU and 1.116 ms on the GPU. Preparing those IDs from Entity
triples took another 7.934 ms on the host for either method.

## What runs on each device?

Start with individual Similarity decisions. The host gives each observed
unordered pair an integer ID, merging pairs tied by the decisions. It draws
arrows from shorter to longer distances. Number the groups with no outgoing
arrows first, then groups whose arrows all point to those, and so on.

For each group, store one bit per group it can reach. Start with its own bit and
combine the rows of its immediate successors using bitwise OR. The
[GPU shader](closure.wgsl) runs one dispatch per layer. Each invocation writes
one 32-bit word of one row. The [one-core C++ implementation](closure.cpp) uses
the same rectangular array and skips the known zero suffix of each successor
when adding it to the row.

An Entity question gives us two IDs. Equal IDs mean a tie. Otherwise only the
higher ID can reach the lower one. One bit tells us whether that preference is
forced or all three answers remain possible. The benchmark only asks questions
involving observed pairs.

## Results

Median milliseconds over 48 paired blocks. Ratios are medians of paired CPU time
divided by GPU time. Values above one favor the GPU. Brackets give simultaneous
intervals with at least 95% coverage across 14 comparisons, using the 14th and
35th sorted ratios and a Bonferroni adjustment under the independent-block
assumption.

| Index build after shared preparation |      Groups | Layers |   CPU |   GPU |            CPU / GPU |
| ------------------------------------ | ----------: | -----: | ----: | ----: | -------------------: |
| Space AI words                       |      27,161 |      9 | 5.421 | 4.811 | 1.163 [1.106, 1.194] |
| Dense synthetic                      | 1,335–1,452 |    100 | 0.057 | 1.665 | 0.034 [0.032, 0.038] |

The word table occupies 92.2 MB. The synthetic table occupies about 0.25 MB. The
latter gives the GPU much less work per dispatch. The common Python and NumPy
graph preparation took 30.641 ms for words and 5.662 ms for synthetic data. Both
backends reuse their storage.

| Questions              | Lookup CPU | Lookup GPU |     Lookup CPU / GPU | Fresh CPU | Fresh GPU |      Fresh CPU / GPU |
| ---------------------- | ---------: | ---------: | -------------------: | --------: | --------: | -------------------: |
| Words, 3,000 implied   |     0.0275 |      0.236 | 0.096 [0.079, 0.121] |    36.315 |    35.837 | 1.014 [1.010, 1.019] |
| Words, 262,144 sampled |      1.014 |      1.116 | 0.917 [0.874, 0.953] |    45.060 |    44.468 | 1.015 [1.008, 1.017] |
| Dense, 3,000 sampled   |     0.0078 |      0.202 | 0.038 [0.035, 0.042] |     5.845 |     7.603 | 0.765 [0.757, 0.781] |
| Dense, 262,144 sampled |      0.202 |      0.722 | 0.290 [0.269, 0.304] |    13.556 |    15.624 | 0.867 [0.859, 0.873] |

Lookup starts with two pair IDs per question on the host and ends when every
answer mask is back on the host. GPU times include uploads, submission, waiting
and answer readback. The reachability table stays on the device. Fresh time
charges each batch the full index build plus shared graph preparation and batch
encoding. We measured those common steps once per input and added the same cost
to both backends. The [analysis](analyze.py) also prints resident times
including batch encoding. Device initialization, compilation, allocation, input
generation and correctness checks are outside the timers.

We randomized workload, device and batch order, rebuilding both tables once per
block. Each device processed both batch sizes on that table. The word trials
reuse the [same 34,691 decisions](../../../#following-chains). Small word
batches have two-step proofs. Other batches [sample](../search/samples.py)
without replacement among triples with two observed pairs, randomizing which
alternative comes first. The dense trials use fresh
[96-Entity records](../../../cases.py) with 9,024 decisions. All **25,453,824**
answer masks per device matched [Python Transitive Closure](../../../chains.py),
including ties and unforced questions.

These estimates apply to these implementations and one Ryzen 9 9950X with its
integrated Radeon (RADV RAPHAEL_MENDOCINO, Mesa 26.3.2). A large packed table is
only one way to answer sparse word questions. Compare
[direct search](../search/) before deciding to build one. The host preparation
and encoding implementations differ between those experiments.

## Reproduction

From the repository root with the Space AI snapshot in
`~/projects/space-ai/space/words.csv`, Python 3.12 or newer, uv, g++ and an AMD
integrated Vulkan adapter. We used GCC 16.2.1 and one host core. The
[driver](benchmark.py) rejects software adapters and discards a warmup block.
Use a fresh output path.

```bash
dir=ai/inference/experiments/algorithms/selection/gpu/closure
mkdir -p tmp/selection/gpuclosure
g++ -O3 -march=native -fopenmp-simd -shared -fPIC "$dir/closure.cpp" -o tmp/selection/gpuclosure/closure.so
taskset -c 9 env PYTHONPATH=. PYTHONHASHSEED=0 OPENBLAS_NUM_THREADS=1 uv run --no-project "$dir/benchmark.py" tmp/selection/gpuclosure/closure.so tmp/selection/gpuclosure/results.csv
python3 "$dir/analyze.py" tmp/selection/gpuclosure/results.csv
```

To analyze the [recorded trials](results.csv), run `analyze.py` without
arguments.
