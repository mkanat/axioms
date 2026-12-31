# Replaying the independent passage experiment

From the repository root, use Python 3.12 or later, g++ with C++20 support, curl
and the SHA-256 utility. The comparisons use the Python standard library and
standalone C++ programs. Allow about 23 GiB of temporary disk for both sets of
predictions at once. All paths for the commands below are relative to this
repository.

## From unpaired passages to observations

Start with the
[corpus instructions and source notices](../../corpus/editions/README.md).
Verify the frozen plan and code and the same exact corpus files. Read the
[decisions](plan.md) and [controls](controls.md) for the reasons for each run.

```sh
D=ai/training/editions/discover
O=tmp/symbols/editions/discover
M=ai.training.editions.discover
PAIRS="bbe-ylt bbe-bsb bsb-asv dby-bbe asv-web"
MORE="bsb-ylt bbe-asv asv-ylt dby-ylt"
sha256sum -c "$D/before.sha256"
sha256sum -c "$D/supplement.sha256"
python3 -m ai.training.corpus.editions.prepare
python3 -m ai.training.corpus.editions.overlap
sha256sum -c ai/training/corpus/editions/prepared.sha256
python3 -m unittest "$M.test_discover" "$M.test_diagnostics"
python3 -m "$M.train" $PAIRS $MORE
python3 -m "$M.bridges"
python3 -m "$M.book_halves" train
python3 -m "$M.replay" train $PAIRS $MORE
python3 -m "$M.collect" training
```

[train.py](train.py) reads one edition at a time and sorts by projected text.
[passage.hpp](passage.hpp) selects row pairs and records matching positions.
[origins.hpp](origins.hpp) records the sets of positions relative to those
origins. [discover.cpp](discover.cpp) repeats the alignments.
[multiple.py](multiple.py) and [occurrences.py](occurrences.py) vary the number
of partners and the treatment of repeated words. [bridges.py](bridges.py)
combines word links through an intermediate edition.
[book_halves.py](book_halves.py) prepares the secondary study in which selected
books are withheld on one or both sides. Its [quota comparison](quotas.py)
controls the available evidence.

## Issue all held-out comparisons before looking up keys

```sh
for split in dev test
do
    python3 -m "$M.write" "$split" $PAIRS
    python3 -m "$M.book_halves" write "$split"
done
python3 -m "$M.collect" issued
```

[write.py](write.py) and [endings.py](endings.py) enumerate spelling
correspondences. [write.cpp](write.cpp) computes all candidate scores. Each
`.bin` file contains numerators, in native unsigned 16-bit integers, in query
then candidate order. A corresponding `.den` contains weights of the rows. Use a
little-endian host to reproduce the binary digests.

## Audit the answers

```sh
for split in dev test
do
    python3 -m "$M.measure" "$split" $PAIRS
    python3 -m "$M.book_halves" measure "$split"
    python3 -m "$M.replay" "$split" $PAIRS
done
python3 -m "$M.collect" development
sha256sum -c "$D/provenance.sha256"
python3 -m "$M.collect" tables
for split in train dev test
do
    python3 -m "$M.keys" "$split" > "$O/$split.keys.txt"
    diff -u "$D/tables/$split-keys.txt" "$O/$split.keys.txt"
done
python3 -m "$M.reading" test
python3 -m "$M.reading" test --score > "$O/reading.txt"
cmp "$D/tables/reading.txt" "$O/reading.txt"
python3 -m "$M.diagnostic" --score > "$O/diagnostic.txt"
cmp "$D/tables/diagnostic.txt" "$O/diagnostic.txt"
```

[measure.py](measure.py) restores the editorial addresses,
[evaluate.cpp](evaluate.cpp) compares fractions by integer products and
[contrasts.py](contrasts.py) compares results on the same questions.
[keys.py](keys.py) tests the training correspondences themselves.
[reading.py](reading.py) generates the displays for the
[reading study](reading.md) and checks all packet hashes before replaying the
[original responses](ratings.tsv). Additional readers can give different
responses. [diagnostic.py](diagnostic.py) performs the
[additional word test](diagnostic.md).

[collect.py](collect.py) packages the results. The three lines of
[provenance.sha256](provenance.sha256) cover the original training files,
development tables and sealed test predictions. For each set, take a SHA-256 of
each file, two spaces, the relative path, and a line break. Sort those lines by
path in byte order and hash the resulting file. The training digest omits four
unused controls for each of the last four pairs. The original runs on those
editions supplied only the intermediate links. This packaging script was added
after [the initial freeze](before.sha256) and before scoring.

## What to inspect

Under `$O/bbe-ylt/train/` inspect `first.rows` for the selected rows and their
aligned positions, all zero-based. `first.counts` gives the two words, numbers
of rows containing them on their respective sides, an indicator for selection by
the unique reciprocal edge rule and counts under topic, gap, edge, opposite,
equal, point and flank. The learned link files have suffix `.words`.
`second.rows` and `third.rows` track renewed alignments.

[replay.py](replay.py) independently calculates the training paths for every
recovered pair in all three rounds of the nine full inventories. It also checks
a complete list of candidate scores and ranks for one fixed query per rule in
each main or comparison edition panel. It checks the intended address, unique
winner and exchange partner for every query under literal, whole-row, interval
and edge matching with multiple partners, and every 61st query for the other
rules. The book halves use the same comparisons, with separate outputs.

Use [trace.py](trace.py) to reconstruct a particular alignment. Supply the
zero-based row in the original partition before sorting.

```sh
python3 -m "$M.trace" test 3218 --panel full --method gap_either
python3 -m "$M.trace" test 1616 --panel full --method again
python3 -m "$M.panel" seated sat
python3 -m "$M.panel" neighbour friend --stage second --edge
```

The [development](tables/dev-results.tsv) and [test](tables/test-results.tsv)
tables include every rule on the whole set. They retain all screens for the main
comparison, book details for its four main methods and a selection of screens
for the other editions. `$O/<pair>/<split>/<panel>/results.tsv` retains all
screens for every method.

- `supported` counts correct candidates with a positive score. `alone` counts
  unique first places. `first`, `ten` and `chapter` give fractional credit for
  ties with the correct answer at rank one, through rank ten, or at rank one
  limited to that chapter. Zero scores are eligible.
- `wins`, `losses`, `ties` compare two correct assignments against exchanging
  the two answers. Both members of each fixed pair must pass the screen.
- `broad` requires no shared narrow Mass, `none` no shared Mass and `clear` no
  overlap flag. `nonempty` requires retained words on both sides. `per_chapter`
  selects one fixed question per chapter.
- The paired comparisons for [development](tables/dev-paired.tsv) and
  [test](tables/test-paired.tsv) report `gains`, `losses`, `books_up` and
  `books_down` in **unique** first places. `net` uses fractional tie credit. The
  [link inventory](tables/links.tsv) counts retained word pairs.

## Independent order check

[The order audit](audit_order.py) was added after the study. Run it once the
three manifests in `$O` have been computed. Allow an additional 4 GiB of
temporary space for a second working directory.

```sh
PYTHONHASHSEED=181 python3 -m "$M.audit_order"
```

The audit creates a fresh directory. Each edition and partition has its own
permutation of the source lines. There are no editorial keys or overlap files
available in that working directory. The book halves alone need the book field.
The audit prepares them in a separate temporary directory with the book field
alone, independently permuting each edition within each book beforehand. It then
discards that directory.

The replay with Python 3.12 matched all 408 original training files and 720 test
comparison files byte for byte, including every one of the 333 full 4,480 ×
4,480 matrices. This checks independence from the input row order. It does not
remove repetitions or shared source material. We also repeated the test scoring
in Python 3.12 and 3.14. The candidate ranks, all summary tables and all 16
packets were byte-identical.

## Inspect the word choices and recursive examples

These commands perform additional descriptive checks after scoring. Use the
original packet responses and run `diagnostic --score` above first.

```sh
python3 -m "$M.panel" > "$O/panel.tsv"
cmp "$D/tables/panel.tsv" "$O/panel.tsv"
python3 -m "$M.proximity" > "$O/proximity.tsv"
cmp "$D/tables/proximity.tsv" "$O/proximity.tsv"
python3 -m "$M.audit_training" > "$O/eligibility.tsv"
cmp "$D/tables/eligibility.tsv" "$O/eligibility.tsv"
python3 -m "$M.chain"
for table in single changes chain
do
    cmp "$D/tables/$table.tsv" "$O/chain/$table.tsv"
done
python3 -m "$M.sensitivity" --replay
cmp "$D/tables/margins.tsv" "$O/chain/links.tsv"
cmp "$D/tables/affected.tsv" "$O/chain/affected.tsv"
sha256sum -c "$D/results.sha256"
```

- [panel.py](panel.py) restores the positions and both judgments in each
  comparison. The indices i, j and k correspond to the source x, selected y and
  alternative z. `weight` is what either contributes on its own. `best` is the
  sum before normalization. `forced` is the sum if forced to the specified
  alternative when it too was licensed. `drop` and `plus` give the counts ahead
  of and tied with the answer under the single-permission changes.
  [proximity.py](proximity.py) uses these same cases for the simpler comparison
  of relative positions.
- [audit_training.py](audit_training.py) tests eligibility of the true
  candidates using the actual stored links. [chain.py](chain.py) checks the
  [chosen example](recursion.md) and runs [audit_chain.cpp](audit_chain.cpp) for
  each global omission. In `chain.tsv`, the training index 2106 is the same
  address, 12085 the rival. The `target` and `rival` columns are the
  unnormalized totals. `has_new` marks the presence of the proposed later link.
  `restored` evaluates that inventory with the link added back.
- [sensitivity.py](sensitivity.py) and [audit_changes.cpp](audit_changes.cpp)
  recompute all comparisons that could change when adding one of the new links.
  All other numerators are read from the recorded comparisons. `only` adds a
  link to `edge`, `last` adds it to the other 246 additions. In
  [affected.tsv](tables/affected.tsv), 1 denotes a unique gain and −1 a loss.
  The independent Python replay rescored every candidate for all 105 changes.
