# Selecting a complete archive

[The wrapper](archive.py) tries the [recursive search](README.md) and
[adaptive coding](../multiple/adaptive/) on the same list. It can also consider
precomputed [graph](../multiple/graph/) and [word-vector](../multiple/ordinal/)
archives. The latter are optional. Their specialized fitting programs run
separately, and all fitted data count toward the size.

The input is a four-bit SR01 file with 2 through 6,500 Entities. The practical
limit also depends on available memory. The adaptive encoder runs on the whole
table. This comparison targets storage and full reconstruction. A smaller
archive may take longer to answer a single question.

## Choosing the reader

The first byte tells us how to read the remainder of the file. There is only one
such byte per file. Any further choices among functions within the list are part
of the selected payload.

| Byte | Payload                                | Reader              |
| ---: | -------------------------------------- | ------------------- |
|    0 | Original SR01 file                     | Copy the bytes      |
|    1 | Recursive search result                | `search decode`     |
|    2 | Adaptive coding result                 | `adaptive --decode` |
|    3 | Graph model with corrections           | `graph decode`      |
|    4 | Fitted vectors and learned adjustments | `ordinal decode`    |

The wrapper decodes each candidate from its saved bytes and checks the entire
file against the input, including the header and any padding. A failed check
stops the comparison. Ties go to the first method in the table. The wrapper then
writes the winning stream and checks the file against the selected bytes. The
common reader programs are excluded from all sizes.

If no compressor saves space the tagged archive costs one byte more than the
original. Each method's CSV column gives its payload size before the tag. A
blank column means the method was skipped. The last column, `bytes`, includes
the tag.

## Running the comparison

Build `search` as in the [integrated study](README.md). Put the other readers in
the same binary directory. Use the project's Python and C++20 with the same
library versions as the component studies. From the repository root, with `bin`
set to that directory, run

```sh
d=ai/inference/experiments/functional/integrated
for method in adaptive graph ordinal; do
    g++ -O3 -march=native -std=c++20 "$d/../multiple/$method/mix.cpp" -o "$bin/$method"
done
src=tmp/fc-panel/animals.bin
out=$(mktemp -d)
.venv/bin/python "$d/archive.py" encode "$src" "$out/selected" --bin-dir "$bin"
.venv/bin/python "$d/archive.py" decode "$out/selected" "$out/rebuilt" --bin-dir "$bin"
cmp "$src" "$out/rebuilt"
```

Prepare the [image inputs](../observed/#reproduction) for this example. Decoding
only requires the selected file and its reader.

To reuse a completed search, pass `--tree FILE` or `--adaptive FILE` to
`encode`. Give the component's own output file before adding the tag. Use
`--graph FILE` or `--ordinal FILE` for an existing specialized archive of the
same input. By default the two general encoders run whenever their respective
files are absent. Add `--only-supplied` to skip those runs and compare just the
supplied payloads with the original. All supplied payloads undergo the same
byte-for-byte check. Use `--no-header` when appending results to a CSV.

These research readers assume files written by their corresponding encoders. Use
them only with trusted archives.
