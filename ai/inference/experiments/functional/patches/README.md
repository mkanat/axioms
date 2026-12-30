# Direct lookup with ordinal corrections

The [ordinal fitter](../ordinal/) learned vectors, biases and rank cutoffs from
the frozen [semantic rank list](../../algorithms/compiler/functions/semantic/).
At 288 dimensions, 100 updates and scale 64 it missed 1,147,316 of 18,718,021
ranks. **Crossing the closest cutoff corrected 1,142,362 of the misses.** For
example, if the predictor gives rank 6 just above the boundary with rank 7, a
mark at that position instructs the reader to use rank 7. Only 4,954 marks
require a separate value. Equal margins choose the larger numerical rank.

## Representations

We divide the list into groups of 1,024 entries and store a four-byte start
offset per group plus a final offset. We tested three indexes.

1. **Offsets.** Write a two-byte record containing the position in the group and
   the correct four-bit rank for each miss. Binary search the records. If no
   correction exists, run the predictor.
2. **Mask.** Write 128 bytes per group, setting one bit per miss. If the bit is
   set, check the short list of exceptional replacements at the end of this
   group. Otherwise accept the predictor. A marked position with no replacement
   crosses the nearest cutoff.
3. **Elias–Fano.** Replace the mask with the sorted list of marked positions. As
   in
   [Vigna's description](https://vigna.di.unimi.it/ftp/papers/QuasiSuccinctIndices.pdf#page=3),
   store low bits directly and represent high bits by counts in unary. Each
   group has a two-byte count, a bit string with a run of ones and a terminating
   zero for each of 64 buckets, then four low bits per mark. Each stream starts
   on a byte boundary. Selecting consecutive zeros locates the low bits for the
   requested bucket. Inspect at most 16 of those fields. Handle a mark as in the
   mask layout.

The [lookup program](lookup.cpp) checks each rank for all three indexes. A query
uses two integer Entity IDs. The reader computes the triangular index and uses
AVX-512 VNNI to take the dot product of signed byte vectors. To use an unsigned
first operand it adds 128 to each coordinate and adjusts the second bias by
subtracting 128 times that vector's coordinate sum. This second bias table is
included below.

## Measurements

These results use the same 288-dimensional predictor at scale 64. The combined
sizes count all array payloads, including extra biases, a padded cutoff, guard
bytes for unaligned reads, and an allowance of 26 bytes for the same header size
as the ordinal archive. They exclude allocator overhead and program code. The
direct indexes were tested in memory.

| Method                |     Bytes | Median ns per rank |
| --------------------- | --------: | -----------------: |
| Original packed ranks | 9,359,021 |               3.03 |
| Offsets               | 4,179,078 |              36.61 |
| Mask                  | 4,234,194 |               9.31 |
| Elias–Fano            | 2,806,909 |              25.52 |

The smallest indexed layout in [these trials](results.csv) saves 70.0% over the
packed table. The mask takes more memory but answers a query with fewer
dependent reads. The sequential [ordinal archive](../ordinal/) takes less space
if the workload does not require individual lookups. The best parameters differ
for each layout.

We used one logical CPU on a Ryzen 9 9950X. In each of 24 blocks after one
discarded block we sampled 65,536 uniform random unordered pairs. Each method
saw the same queries, ran in a shuffled order, and first read a separate warm-up
batch. The timer includes the output byte per rank. Checking all outputs
followed the timed methods. The reported throughput does not include training or
opening files. Other jobs ran concurrently. Across the eight parameter settings,
packed medians varied from about two to six nanoseconds even though that input
never changed.

## Reproduction

Prepare the semantic list and NumPy wheel from the
[fitting experiment](../ordinal/#reproduction). From the repository root on
Linux with GCC 16.2, AVX-512 VNNI and BMI2, run

```bash
d=ai/inference/experiments/functional/patches
out=$(mktemp -d)
lib=$(realpath .venv/lib/python*/site-packages/numpy.libs/*blas*)
export LD_LIBRARY_PATH=$(dirname "$lib") OPENBLAS_NUM_THREADS=3 OMP_NUM_THREADS=3
table=tmp/semantic-ranks/ranks.bin
g++ -std=c++20 -O3 -march=native "$d/../ordinal/fit.cpp" "$lib" -o "$out/fit"
g++ -std=c++20 -O3 -march=native "$d/lookup.cpp" -o "$out/lookup"
for k in 192 256 288 384; do
  steps=100
  if [ "$k" = 384 ]; then steps=170; fi
  taskset -c 10-12 prlimit --as=3221225472 -- "$out/fit" "$table" "$out/b$k." "$k" "$steps"
done
taskset -c 8 "$out/lookup" "$table" "$out/b192.100" "$out/b256.100" "$out/b288.100" "$out/b384.170" > "$out/results.csv"
```
