# Reproducing the paragraph writer

For an immediate trial without a downloaded corpus see
[the interface](usage.md). For the full study start at the repository root on a
little-endian Linux host with Python 3.12 or later and `g++` with C++20. The
writer uses only the standard libraries. Allow space for the
[paired source](../../corpus/descriptions/files.md), the separate
[inventory](../checks/inventory.py), the 3.0 GiB shared position index and a few
GiB of decisions and evidence. Large position tables are memory mapped. Each
command uses one worker.

## Preparation

Create `tmp/symbols/descriptions/train.first.txt` and
`tmp/symbols/descriptions/train.clean.txt` using the paired source procedure.
Empty observations preserve their positions. The other splits have the same
layout. These commands build the training index and two nested smaller indexes
once, in previously unused locations. Retain the existing index if already used
by the experiment going in the other direction.

```sh
writer=ai.training.descriptions.write
checks=ai.training.descriptions.checks
python3 -m "$writer.encode"
python3 -m "$writer.run" sites
python3 -m "$writer.scale" index --step 100
python3 -m "$writer.scale" index --step 10
```

[encode.py](encode.py) assigns the same positive numbers to equal case-folded
Masses across the two rows. It retains the spellings. [sites.cpp](sites.cpp)
makes sorted arrays of positions, plus the whole description multiplicity and
the numbers of training pairs containing each Mass in either or both rows. The
index stores no dictionaries or grammatical classes. It uses
[the common position reader](../../prose/position.hpp).

## Separate visible and hidden rows

Use `split=dev` to reproduce development. For a held-out replication, freeze the
method choices and all writer code first, then use `split=test` throughout. The
code and labels for the choices are common to both splits. The steps below are
grouped by visibility. During development the original experiment preceded the
follow-ups, which saw earlier development results.

A request line has four tab-separated fields. These are the zero-based article
ordinal, the length in Masses of the visible description opening, the tokenized
paragraph and the visible opening itself. An answer has the same first two
fields followed by the state and the proposed **remainder**. The state
distinguishes End from abstention and truncation even for empty fields. In
particular the request contains no correct length. For a blank request neither
the writer nor the request preparation program needs a short row from this
split.

```sh
split=dev
python3 -m "$checks.requests" "$split" blank
python3 -m "$writer.run" blank --split "$split"
python3 -m "$writer.scale" blank --step 100 --split "$split"
python3 -m "$writer.scale" blank --step 10 --split "$split"
python3 -m "$writer.again.run" issue --split "$split"
python3 -m "$writer.breadth.run" issue blank --split "$split"
python3 -m "$writer.direction.run" issue --split "$split"
python3 -m "$writer.combine.run" issue --split "$split"
```

The [primary writer](make.cpp) also records its retained sources in
`$split.evidence.tsv`. The first eight fields give article, training article,
aligned position in the visible paragraph, position in the prior paragraph, run
length, extra aligned positions, successful return of the proposed row and
number of transfers. Each transfer appends seven more fields. These are the
start positions in the visible, old and short rows, visible and old widths, and
matching flank lengths to the left and right. Positions start at zero.

Seal blank answers for all writers before making any supplied openings available
for the held-out split. On a held-out run also publish the frozen blank aliases
now. On development only, publish each alias after scoring that mode of the
breadth study. Publication checks the development ranking.

```sh
if [ "$split" = test ]; then
  python3 -m "$writer.breadth.selection" blank --split "$split"
fi
python3 -m "$checks.requests" "$split" prefix
python3 -m "$writer.run" prefix --split "$split"
python3 -m "$writer.breadth.run" issue prefix --split "$split"
if [ "$split" = test ]; then
  python3 -m "$writer.breadth.selection" prefix --split "$split"
fi
```

No previous or subsequent request is needed to determine an answer. The main and
breadth readers retain same-paragraph evidence for faster sequential requests.
The literal lookup also caches large matching groups. Compare exact bytes after
shuffling the order of cuts and articles, and check every terminal state.

```sh
for mode in blank prefix; do
  python3 -m "$writer.replay" "$mode" --split "$split"
  python3 -m "$writer.replay" "$mode" --area breadth --split "$split"
done
python3 -m "$writer.replay" blank --area again --split "$split"
python3 -m "$writer.replay" blank --area direction --split "$split"
python3 -m "$writer.replay" blank --area combine --split "$split"
python3 -m "$writer.combine.certify" --split "$split"
```

## Assessment only after replies

Each issuance writes a SHA-256 manifest under `tmp/symbols/descriptions/write/`
or the corresponding study directory. Checksums of the replies are verified
before scoring. The aggregate files contain counts. Divide by `requests` for
rates over observations. The [score definitions](score.py) include immediately
correct End with the next Mass, count whole replies only with a correct boundary
and retain abstentions and limits among the misses. The `pairs` group requires
both rows. The `all` group keeps every labelled observation even if its
paragraph was empty.

```sh
for mode in blank prefix; do
  python3 -m "$writer.score" "$mode" --split "$split"
  python3 -m "$writer.breadth.run" score "$mode" --split "$split"
  if [ "$split" = dev ]; then
    python3 -m "$writer.breadth.selection" "$mode" --split "$split"
  fi
  python3 -m "$writer.breadth.contrast" "$mode" --split "$split"
done
python3 -m "$writer.moves" "$split"
python3 -m "$writer.scale" compare --split "$split"
python3 -m "$writer.again.run" score --split "$split"
python3 -m "$writer.direction.run" score --split "$split"
```

The [possibility checks](support/plan.md) require the independent training
inventory. After building the [checks index](../checks/exposure.py), prepare the
reference inventory once if missing and run the separate diagnostic. It uses
published descriptions and emits counts only.

```sh
python3 -m "$checks.inventory" "$split"
python3 -m "$writer.support.measure" --split "$split"
python3 -m "$writer.combine.run" score --split "$split"
dir=tmp/symbols/descriptions/write/direction
python3 -m "$checks.inventory" "$split" \
  "$dir/$split.open_left_raw.blank.tsv" "$dir/$split.open_right_raw.blank.tsv" \
  "$dir/$split.parallel_raw.blank.tsv" "$dir/$split.open_left.blank.tsv" \
  "$dir/$split.open_right.blank.tsv" "$dir/$split.parallel.blank.tsv"
python3 -m "$writer.direction.novel" --split "$split"
python3 -m "$writer.archive" "$split"
```

The last command verifies the small checked-in tables and large-file checksums.
The original publication used `--save` to record them. The
[independent audit](verify/README.md) includes direct position search, checks of
the physical rows, vote replay and inverse placements. It has its own commands.

## Smaller checks

For the first 75,000 training rows and first 1,000 development articles, append
`--pilot` to the main preparation, request, writing, replay and scoring
commands. Omit scaling, development choice publication, choice contrasts, the
six-file inventory, `direction.novel` and `archive`. The rehearsal uses a
separate directory under `pilot/` and a highly unrepresentative article order.
Never combine it with the full measurements.

The unit tests build their own tiny observations.

```sh
python3 -m unittest \
  "$writer.test_write" "$writer.test_score" "$writer.again.test_again" \
  "$writer.again.test_trace" \
  "$writer.breadth.test_breadth" "$writer.direction.test_direction" \
  "$writer.direction.test_paths" "$writer.direction.test_novel" "$writer.combine.test_combine" \
  "$writer.support.test_support" "$writer.verify.test_verify"
```
