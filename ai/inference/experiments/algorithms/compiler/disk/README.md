# Reading two ranks from storage

An individual Entity question needs two rank lookups once every individual
answer is known to be forced. **For a single question, the cost of retrieving
two uncached pages dominated both the choice of rank format and the choice of
read method.** A fresh mapping incurred extra page faults even for cached file
pages. Reusing the same mapping was faster when revisiting the same ranks.

These are bounded measurements of the reads alone. We generated _addresses_ for
1,048,576 Entities and stored only sampled ranks in a private 256 MiB file. The
experiment did not build, certify or time a multi-terabyte Universe.

## Results

Times are median microseconds per question across 32 paired trials on one CPU
core. Each question reads two ranks at known offsets and compares them. A single
query has two randomly chosen alternatives and a random subject. The
128-question batches use either fresh random subjects or one common subject.

| Workload    | Rank layout | Median pages per batch | Evicted, mmap | Evicted, pread | Cached, fresh mmap | Cached, pread |
| ----------- | ----------- | ---------------------: | ------------: | -------------: | -----------------: | ------------: |
| Single      | Global      |                      2 |        130.22 |         125.77 |               1.69 |          0.33 |
| Single      | Local       |                      2 |        126.12 |         123.99 |               1.80 |          0.35 |
| Random      | Global      |                    256 |        109.20 |         107.95 |               1.22 |          0.42 |
| Random      | Local       |                    256 |        110.08 |         108.00 |               1.18 |          0.39 |
| One subject | Global      |                    246 |        106.62 |         105.05 |               1.21 |          0.43 |
| One subject | Local       |                  218.5 |         94.53 |          92.43 |               1.02 |          0.35 |

For a single global comparison, mmap time divided by pread time had a median of
1.00 [0.84, 1.15] with the pages evicted and 5.06 [4.15, 6.25] with the file
pages cached and no existing page table entries. Repeating the same random batch
64 times on the existing mapping reduced the measured cost of the global lookup
loop to 1.52 **nanoseconds** per question against 210.5 ns with pread. This last
case reuses just 256 rank locations and permits pipelining across questions. It
illustrates the cost of issuing two system calls per question with a hot working
set. It gives no estimate of latency for new questions in a large file.

- **Global ranks.** Store one five-byte value per unordered pair. At this size,
  819 entries per 4 KiB page would require 2.75 TB.
- **Local ranks.** For each subject, store one three-byte rank for every other
  Entity. At 1,365 entries per page this would require 3.30 TB. For the
  common-subject batch the smaller working set saved reads. With pages evicted,
  the median global/local time ratio was 1.12 [1.04, 1.17] for mmap and 1.13
  [1.06, 1.17] for pread. For random subjects both intervals included 1. Other
  packing schemes change the space and page counts.

Use the smaller global layout as a starting point for arbitrary subjects. For
many questions about one subject, test a cache of the relevant local rows before
committing to a larger file. Neither table alone implies that all Collection
answers are forced.

## How we sampled rank reads

The [experiment](reads.cpp) applies a fixed permutation to the Entity IDs. For
permuted endpoints $i<j$, the global rank is $j(j-1)/2+i$. Local ranks use the
permuted order of the alternatives, omitting the subject. For a fixed subject
both constructions order the alternatives identically. This particular example
has a compact formula. We use it to check the two readers on the same strict
comparisons without storing a full graph.

We compute file offsets using the original IDs, using triangular indexing for
the global table and row-major indexing without a diagonal for the local table.
We place each sampled logical page on a distinct, randomly selected scratch
page, preserving positions and shared pages within each layout. Unqueried bytes
contain pseudorandom filler. No rank spans two pages. This preserves the number
of distinct pages while losing physical locality between neighboring pages. The
smaller address range also changes page table and storage behavior.

The private file is synchronized before the test. In each trial we shuffle the
twelve combinations of read method, layout and workload. For each combination we
run the following phases in order.

1. Ask Linux to evict only this file with `POSIX_FADV_DONTNEED`. Verify that
   none of the requested pages are resident with `mincore`. Use random-access
   hints to limit read-ahead. Time a single pass.
2. Verify every requested page is resident with `mincore` on a fresh mapping.
   Time another pass.
3. Keep the mapping and repeat the same pass 64 times.

We check the decoded results against expected checksums and compare the change
in `/proc/self/io`'s `read_bytes` with the page count. Every evicted run
recorded 4,096 bytes per distinct page, every cached run zero. The drive may
cache data internally. Opening files, mapping, preparing offsets, inspecting the
page cache, translating words and checking answers are outside the timer. There
is no concurrent or asynchronous I/O in this test.

The [analysis](analyze.py) computes median paired time ratios from the
[raw data](trials.csv). Brackets are simultaneous 95% binomial intervals with
Bonferroni adjustment over 18 method and 18 layout contrasts. They assume
independent blocks. Background activity can correlate timings. The results
describe one Ryzen 9 9950X system running Linux on Btrfs with an NVMe drive.

## Reproduction

From the repository root on a 64-bit Linux machine with 4 KiB pages, choose a
CPU and a scratch directory on the device to measure. The run here used GCC
16.2.1. Peak resident memory was about 8 MiB in addition to the operating
system's file cache. The scratch file is unlinked immediately after creation.

```bash
d=ai/inference/experiments/algorithms/compiler/disk
out=tmp/compile-study/disk
mkdir -p "$out"
g++ -O3 -std=c++20 -Wall -Wextra -Werror "$d/reads.cpp" -o "$out/reads"
(cd "$out" && taskset -c 7 timeout 90s prlimit --as=3221225472 -- ./reads >trial-run.csv)
.venv/bin/python -m ai.inference.experiments.algorithms.compiler.disk.analyze
```

The last command analyzes the checked-in results. Supply `"$out/trial-run.csv"`
as the final argument to analyze the new run.
