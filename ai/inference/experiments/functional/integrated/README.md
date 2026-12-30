# Recursive Function Selection

This is the experiment in
[Part V of Functional Compression of Similarity Ranks](../../../../functional_compression.md#part-v-recursive-function-selection).
The input is a complete list of ranks for unordered pairs. The output is a file
from which a separate reader recovers the whole list. All 65 selected files
reproduced their inputs byte for byte.

## Search

The [tree encoder](search.cpp) starts with the original Entity numbers and then
tries up to three [additional assignments](labels.md) one at a time. It fits
[formulas and corrections](functions.md) and proposes
[divisions between formulas](cuts.md). A division applies to a set of pairs and
can give noncontiguous parts of the list.

For each part, draw up to 98,304 pairs. Use all the pairs in random order when
they fit and sample with replacement otherwise. Start the formula search with up
to 4,096 of them and up to 24 nearby three-by-three grids. Measure the complete
description for the zero predictor, up to two leading base formulas and up to
two additional formulas from fitting the errors. One formula can contain
multiple terms. At most one division is explored per part. Stop branching after
three divisions along a path, below 128 pairs, when the base description is at
most eight bytes or when there is no usable division. Each division costs six
bytes even before its two children.

Compare the cost of each part with that of both children plus the division. Keep
the smaller alternative, preferring the undivided part on a tie. Count the
header and any Entity labels once per tree. Retain the packed input as a
fallback. Reopen each complete variant, regenerate the original file and check
it. The [outer program](archive.md) compares the tree with earlier-rank
prediction, the packed list and any supplied specialist archives.

## File format

The original SR01 file has a ten-byte header and four bits per rank minus one,
low bits first. Values run in increasing order of the lower Entity number, then
the higher number. The last unused half-byte is zero. The tree file starts with
RF01, the Entity count and a byte giving the width of each additional label. A
width of zero means the original numbers suffice. Labels start at the low bit
and the last byte is padded with zeros. Counts and lengths use seven low bits
per byte, least significant group first, with the top bit set when another byte
follows.

- A branch contains byte 1, the length of a test, the test itself and the two
  child descriptions, true side first.
- A terminal part contains byte 0, the formula length, the formula and a
  correction sequence. A length of zero predicts zero.
- Each correction is the target minus the prediction modulo 16. Tag 0 means all
  are zero. Otherwise store the tag, byte count and payload. Tag 1 packs all the
  corrections. Tag 2 records each nonzero correction as a variable-length
  integer equal to 16 times the number of preceding zeros since the previous
  correction, plus the correction. Try this when at most a quarter of
  predictions are wrong. Tags 3 and 4 apply Zstandard at level 3 to the
  respective representations when at least 32 bytes long. Use the shortest
  complete sequence.

The outer program adds one byte identifying the reader. The readers are common
to the tests and their code size is excluded.

## Results

We used the [17 earlier lists](../panel/) and the
[24 earlier synthetic lists](../multiple/) for development. Their generation
rules were known when we chose the available functions. We froze the general
search before seeing the rules of [12 additional universes](holdout/). Each new
universe appeared in two numberings. These are paired measurements on synthetic
data. They give no estimate of how common any outcome is in human judgments.

[Tree measurements](tree.csv) are standalone bytes including the packed
fallback. Each column takes the best result among the options it allows.

| Column                            | Choices                                                                                                 |
| --------------------------------- | ------------------------------------------------------------------------------------------------------- |
| single                            | Original numbering, no divisions, base formulas                                                         |
| residual                          | Also allow terms fitted to errors                                                                       |
| original_tree                     | Also allow divisions                                                                                    |
| labels_unsplit                    | All numberings and refinements, no divisions                                                            |
| tree_without_refinement           | All numberings and divisions, base formulas at the leaves                                               |
| full                              | All options                                                                                             |
| numbering                         | Index in the proposed list of assignments, zero for original numbers                                    |
| leaves, split_bytes, extra_leaves | Terminal parts, bytes for tests and terminal parts using formulas fitted to errors in the selected tree |

The comparisons share proposed divisions. Removing refined formulas at the
leaves does not remove their influence on where we tried to divide a part. This
measures the benefit of admitting those formulas at fixed proposed divisions. It
does not measure how much time we would save by skipping the search for them.

| Option removed                          | Larger tree on new files, of 24 | Larger file when earlier-rank prediction is also available |
| --------------------------------------- | ------------------------------: | ---------------------------------------------------------: |
| Additional Entity numbers               |                              15 |                                                          2 |
| Divisions                               |                              19 |                                                          4 |
| Formulas fitted to errors at the leaves |                               8 |                                                          1 |

[Selected files](results.csv) include one reader byte in the last column only.
On two development lists we supplied separately fitted archives, one graph and
one coordinate model. On the 24 new files, the recursive search won five times,
earlier-rank prediction won seventeen times and packing won two ties. All five
wins for the tree used the original numbering.

We also compared the minimum of the two general methods and packing with the
minimum of [six prior searches](prior.csv) and the same earlier-rank predictor.
This compares standalone sizes before reader tags. The earlier experiments use
their own readers and accounting conventions. They are benchmarks, not
additional readers in the new program.

| Inputs                 | Seven prior searches, bytes | Two general methods with packing, bytes | Smaller | Equal | Larger |
| ---------------------- | --------------------------: | --------------------------------------: | ------: | ----: | -----: |
| Development, 41        |                  16,658,143 |                              16,606,658 |      13 |    16 |     12 |
| Original numbering, 12 |                     422,321 |                                 427,631 |       3 |     6 |      3 |
| Random numbering, 12   |                     464,595 |                                 467,933 |       0 |    11 |      1 |

The two-method search missed the earlier best on the periodic substitutions,
nested groups, noisy split and renumbered polynomial. For example, the
[cluster search](../multiple/clusters/) gave 664 bytes for the renumbered
polynomial against 4,002 here. Its unpermuted version took just 27 bytes here.

## Follow-up with additional functions

After the rules were revealed, we fitted [32 coordinates](ordinal.sh) to each of
the 24 lists, with 100 iterations, base 14, power 2 and update shift 14. We also
[counted links and corrections](graph.csv) for the graph model. After inspecting
the counts we restricted the graph encoder to lists with at most one record per
sixteen pairs. The two sparse lists each required 1,577 records. All others
needed at least 235,115. The cutoff is exploratory. We have no graph archive
sizes for the 22 skipped lists.

The [second comparison](followup.csv) used the same two general encoders. The
graph won on both versions of the network. Coordinates won on both versions of
the grid, topics and voting examples. All 24 selected files were read back and
checked. Including the reader byte, the sum for the two numberings dropped from
895,588 to 711,787 bytes. Summing sizes gives the cost of storing this
particular collection.

## Reproduction

Start at the repository root with Bash, the project Python environment, GCC with
C++20 and Zstandard. Prepare the [17 original files](../panel/#reproduction),
the [24 development files](../multiple/#unseen-inputs-and-reproduction) and
[24 additional files](holdout/#reproduction). Build the
[graph archive](../multiple/graph/#reproduction) and
[coordinate archive](../multiple/ordinal/#reproduction) for the two original
word lists. Set the shell variables `graph` and `ordinal` to the resulting
`0-15.bin` and `semantic.ms` paths before running these commands.

```bash
d=ai/inference/experiments/functional/integrated
bin=$(mktemp -d)
g++ -std=c++20 -O3 -march=native -Wall -Wextra "$d/search.cpp" -o "$bin/search" -lzstd
for method in adaptive graph ordinal; do
    g++ -O3 -march=native -std=c++20 "$d/../multiple/$method/mix.cpp" -o "$bin/$method"
done
bash "$d/run.sh" "$bin" "$graph" "$ordinal"
diff "$d/results.csv" "$bin/results.csv"
diff "$d/tree.csv" "$bin/tree.csv"
.venv/bin/python -m ai.inference.experiments.functional.integrated.prior > "$bin/prior.csv"
diff "$d/prior.csv" "$bin/prior.csv"
bash "$d/graph.sh" "$bin/graph" tmp/fc-graph-held > "$bin/graph.csv"
diff <(cut -d, -f1-4 "$d/graph.csv") <(cut -d, -f1-4 "$bin/graph.csv")
bash "$d/ordinal.sh"
bash "$d/followup.sh" "$bin" > "$bin/followup.csv"
diff "$d/followup.csv" "$bin/followup.csv"
.venv/bin/python "$d/check.py"
```

The graph script takes the record construction from the existing encoder and
restricts it to mode 15. It checks the archive with the original reader. The
last three columns of graph.csv record individual elapsed times in milliseconds.
Timing and floating-point fitting can vary across machines.

For the [timings](timings.csv) we ran
`taskset -c 13 bash "$d/measure.sh" "$bin"` on a Ryzen 9 9950X. Each trial ran
the default program from scratch and compared its archive with the previous run.
GNU time reports elapsed seconds and maximum resident size in KiB. This is the
peak for a process, not a sum across simultaneous processes. The numbers include
startup and file I/O. They describe three runs on one machine.

To reproduce the small example of fitting a formula to the errors, run

```bash
.venv/bin/python - "$bin" <<'PY'
from pathlib import Path
import struct
import sys

n = 768
v = [(b - a + (a & 1)) % 16 for a in range(n) for b in range(a + 1, n)]
header = struct.pack("<4sIBB", b"SR01", n, 16, 4)
data = bytes(x + 16*y for x, y in zip(v[::2], v[1::2]))
Path(sys.argv[1], "parity.bin").write_bytes(header + data)
PY
"$bin/search" encode "$bin/parity.bin" "$bin/parity.tree"
"$bin/search" decode "$bin/parity.tree" "$bin/parity.out"
cmp "$bin/parity.bin" "$bin/parity.out"
```

The first three sizes printed are 147,274, 1,554 and 15 bytes. The last
description contains a seven-byte header, a five-byte formula and three bytes
specifying the terminal part, formula length and absence of errors.
