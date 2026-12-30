# Label lookup for a compiled word Universe

**Use packed buckets when opening a word file for one question.** At 1,003,516
labels, Python opened a new mapping and found three labels in 11.26
microseconds. Each bucket stores the exact UTF-8 labels next to the Entity IDs
they name. The compiler can keep the IDs chosen for the rest of the graph.

If IDs can change, grouping the labels by bucket and assigning consecutive IDs
reduces the index size. Check the effect of renumbering on the other indexes
before choosing that option. For concentrated batches of related labels in input
order, linear probing was fastest.

## Layouts

Each method maps a canonical UTF-8 label to one Entity ID and that ID back to
its bytes. All indexes store each label once. A hash or prefix only picks where
to search. Every hit requires exact byte equality. These experiments assume
nonempty, distinct labels and use little-endian 32-bit offsets within each label
section.

| Method           | Arrangement                                                                                                             | Entity IDs          |
| ---------------- | ----------------------------------------------------------------------------------------------------------------------- | ------------------- |
| Prefix           | Use the first two bytes (zero-pad a one-byte label) to narrow a binary search over a sorted array of IDs.               | Input order         |
| Sorted           | Same prefix table, binary search directly in label order.                                                               | Lexicographic order |
| Probe            | Use CRC32 modulo the number of slots, store ID plus one, probe linearly to the next empty slot or hit. Two-thirds full. | Input order         |
| Bucket           | Use CRC32 to select a range in a flat ID list, with about two labels per bucket.                                        | Input order         |
| Packed           | Store consecutive length, ID and label records within each hash bucket, with about two per bucket.                      | Input order         |
| One, Dense, Four | Use CRC32 to select a range of consecutive IDs. Aim for one, two or four labels per bucket respectively.                | Bucket order        |

In each format except Packed, the label of Entity `i` lies between byte offsets
`i` and `i+1` in a shared buffer. Packed uses an array of record offsets for
reverse lookup and a 16-bit length per label. These are trusted benchmark
fixtures. A production format needs to check bounds and choose the appropriate
offset width for each section.

## Results

The following medians cover only the label section. The last column includes
opening the file, mapping it and finding three labels in Python. The peak is the
maximum resident memory of a single native build process.

| Layout | File (MB) | Build (ms) | Peak (MiB) | Open and find three (µs) |
| ------ | --------: | ---------: | ---------: | -----------------------: |
| Prefix |     22.80 |     112.79 |      59.43 |                    42.78 |
| Sorted |     18.79 |     112.91 |      47.59 |                    25.72 |
| Probe  |     24.55 |      49.71 |      64.04 |                    16.76 |
| Bucket |     24.55 |      39.11 |      66.09 |                    20.93 |
| Packed |     26.55 |      49.95 |      58.26 |                    11.26 |
| One    |     22.54 |      50.12 |      58.43 |                    14.18 |
| Dense  |     20.53 |      46.00 |      52.77 |                    13.82 |
| Four   |     19.53 |      43.14 |      49.81 |                    13.51 |

Opening a mapping and finding three labels took 1.48 [1.40, 1.59] times as long
for Probe as for Packed and 1.23 [1.19, 1.26] times as long for Dense as for
Packed. These absolute differences are small compared with a typical interpreter
launch. The measurements do not establish a difference in total command-line
latency.

For an existing mapping, each entry below gives the median nanoseconds per label
over batches of 4,096 keys. The samples and input order are identical across
layouts, though some layouts change the IDs.

| Layout | Random hits, C++ | Random hits, Python | Shared prefix, C++ | Shared prefix, Python | Misses, C++ | Misses, Python |
| ------ | ---------------: | ------------------: | -----------------: | --------------------: | ----------: | -------------: |
| Prefix |              451 |               2,376 |                114 |                 2,322 |         413 |          2,415 |
| Sorted |              677 |               2,188 |                139 |                 2,051 |         543 |          2,173 |
| Probe  |              122 |                 590 |                 44 |                   256 |         106 |          1,046 |
| Bucket |              162 |                 635 |                 71 |                   325 |         106 |            684 |
| Packed |              109 |                 440 |                 66 |                   290 |          95 |            413 |
| One    |              122 |                 493 |                 75 |                   302 |          76 |            360 |
| Dense  |              125 |                 463 |                 84 |                   305 |          81 |            455 |
| Four   |              118 |                 545 |                 64 |                   301 |          81 |            626 |

For random hits the paired Probe/Packed ratio was 1.15 [0.92, 1.38] in C++ and
1.29 [1.14, 1.46] in Python. The C++ comparison was inconclusive. On the
shared-prefix sample the ratios fell to 0.75 [0.70, 0.82] in C++ and 0.80 [0.76,
0.82] in Python. The input-order labels in that sample occupied a small
contiguous region of the Probe file. One was particularly effective for misses.
In Python the median paired Probe/One ratio was 2.74 [2.70, 2.81].

## Measurement

The [generator and Python reader](measure.py) use the 6,119 sense labels from
the Space AI word record, stripping the suffix `[1]` exactly as in Space AI. To
the originals we add 81 copies with numbered multibyte prefixes and 82 with
numbered suffixes. The resulting **1,003,516 labels** take 14.51 MB of UTF-8
data. This tests variable lengths, common prefixes and locality under repeated
spellings.

The [native builder and reader](index.cpp) use the same byte format as the
Python reader. Each build starts in a fresh process with the same sequence of
already interned labels. We time index construction through writing and closing
the file, without forcing it to disk. Peak resident memory includes the prepared
input. The compiler checks every key against its reverse lookup after timing,
and also checks ID equality for layouts retaining input order. The measurements
exclude parsing, interning, translating references to new IDs and building the
rest of the Universe.

For fresh mappings, Python opens the file, maps it privately and looks up three
random known labels. We record the median of 33 such trials per block. The
operating system can cache pages. Interpreter startup, close and downstream
inference are outside this measurement.

For an existing mapping each implementation looks up the same 4,096 pre-encoded
keys per batch. The random sample spans the full vocabulary. The shared-prefix
sample comes from one copy of 6,119 labels and thus also has locality in input
order. For misses, we append a question mark to random labels and verify that no
stored label ends with it. The native batch uses one Python foreign-function
call. The Python batch builds a list of answers. The native and Python readers
alternate going first between blocks. They must agree on every returned ID, and
each hit must map back to the queried bytes.

We randomize method order within each block and run methods serially on CPU 7 of
a Ryzen 9 9950X. There are 24 [build blocks](build.csv) and 36
[query blocks](query.csv) after a discarded query warm-up. The
[analysis](analyze.py) reports paired median time ratios with simultaneous 95%
binomial intervals adjusted for 28 pairs of methods across eight timing
measurements. Blocks may share background load. The intervals describe these
runs on this fixed synthetic record.

## Reproduction

From the axioms root on little-endian Linux with GCC, zlib and the Space AI word
record at revision `f2d6e7a`. We used GCC 16.2.1 and CPython 3.15.0rc3.

```bash
d=ai/inference/experiments/algorithms/compiler/labels
out=$(mktemp -d)
words="$HOME/projects/space-ai/space/words.csv"
py="$HOME/projects/space-ai/.venv/bin/python"
measure_label_section() {
  flock /tmp/axioms-compiler-bench.lock taskset -c 7 timeout 120s prlimit --as=3221225472 -- "$@"
}
measure_label_section g++ -std=c++20 -march=native -O3 -Wall -Wextra "$d/index.cpp" -lz -o "$out/build"
measure_label_section g++ -std=c++20 -march=native -O3 -Wall -Wextra -DLIBRARY -shared -fPIC "$d/index.cpp" -lz -o "$out/labels.so"
measure_label_section "$py" -B "$d/measure.py" "$words" "$out" prepare
measure_label_section "$py" -B "$d/measure.py" "$words" "$out" 0 12
measure_label_section "$py" -B "$d/measure.py" "$words" "$out" 12 24
measure_label_section "$py" -B "$d/measure.py" "$words" "$out"
.venv/bin/python -m ai.inference.experiments.algorithms.compiler.labels.analyze "$out"
```

Omit the last command's directory argument to summarize the saved trials.
