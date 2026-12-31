# Reproduce the writing study

Run from the repository root with Python 3.12 or later and g++ with C++20
support. The writers and scorers use the standard libraries. The
[corpus instructions](../../corpus/editions/README.md) cover the English
downloads, version checks and book splits. For a first run with those tools
available, prepare the corpus and set the paths as follows.

```sh
set -e
p=ai/training/editions/write
d=tmp/symbols/editions/write
m=ai.training.editions.write
python3 -m ai.training.corpus.editions.prepare
python3 -m ai.training.corpus.editions.overlap
sha256sum --quiet -c ai/training/corpus/editions/prepared.sha256
sha256sum --quiet -c "$p/before.sha256"
mkdir -p "$d"
```

All large training pairs, requests and forecast ledgers stay under the temporary
directory. The main replay here used about 14 GiB, counting punctuation, words
only and complete drafts. Allow at least 20 GiB for the main and follow-up
ledgers together and additional space for scratch files. The commands replace
generated ledgers at the same paths. The workers are CPU programs. The larger
comparisons can take many minutes apiece.

For just one pair, try the smaller direction first. This compiles its own writer
and generates the development ledger, then scores those openings.

```sh
python3 -m "$m.run" dev asv bsb
python3 -m "$m.score" dev asv bsb > "$d/one-direction.tsv"
python3 -m "$m.total" "$d/one-direction.tsv"
```

For individual prompts see the [command in the overview](README.md). The
[generation rules](procedure.md) explain the different columns. These
[unit tests](test_write.py) and tests of the additional checks include tiny
synthetic examples, even when no English data are available.

```sh
python3 -m unittest $(find "$p" -name 'test*.py' | sort)
```

## Write and verify all forecasts

The main [plan](plan.md), [programs](before.sha256), reading rubric and
independent contemporary examples were fixed before the main test. These
commands regenerate the training pairs, supply the source and all nonempty
target openings, then repeat with punctuation removed. The Start task supplies
only the source. The probes task also supplies requests with six opening
positions.

```sh
for s in dev test; do
  python3 -m "$m.run" "$s"
  python3 -m "$m.run" "$s" --words-only
  python3 -m "$m.start" write "$s"
done
python3 -m "$m.start" write probes
sha256sum --quiet -c "$p/development.sha256" "$p/issued.sha256" "$p/reader_inputs.sha256"
```

The [development](development.sha256) and [test](issued.sha256) manifests cover
the requests, logs and outputs. The [reading inputs](reader_inputs.sha256) also
identify the three sets of forecast files used for the masked sample. These
digests check exact replay. They provide no independent evidence for the dates
or order of analysis.

## Score and compare

The extra crossing of both conditions, full endings, paired readings and
individual intervention are descriptive checks. All reuse the recorded
decisions.

```sh
for s in dev test; do
  python3 -m "$m.score" "$s" > "$d/$s.tsv"
  python3 -m "$m.score" "$s" --words-only > "$d/$s.words.tsv"
  python3 -m "$m.contrast" "$s" > "$d/$s.contrast.tsv"
  python3 -m "$m.contrast" "$s" --words-only > "$d/$s.words.contrast.tsv"
  python3 -m "$m.start" score "$s" > "$d/$s.start.tsv"
  python3 -m "$m.endings" "$s" > "$d/$s.endings.tsv"
  python3 -m "$m.crossed" "$s" > "$d/$s.crossed.tsv"
done
python3 -m "$m.start" score probes > "$d/probes.tsv"
python3 -m "$m.reading" score > "$d/reading.tsv"
python3 -m "$m.paired_readings" > "$d/paired_readings.txt"
python3 -m "$m.witness" > "$d/witness.txt"
for f in "$p/results/"*; do cmp "$f" "$d/$(basename "$f")"; done
```

The reading scorer regenerates which display had each masked identifier and uses
the [3,960 stored ballots](ballots.tsv) to reconstruct the
[reading table](readings.md). To inspect the task packets, run the prepare
action below. It creates 166 input files. Two rounds of 83 fresh sessions each
judged at most 24 displays per session with this [rubric](rubric.md). Gathering
fresh votes would replace the stored judgments. The replay uses the original
ones.

```sh
python3 -m "$m.reading" prepare
```

Inspect the [count tables](results.md) directly or sum them without running the
writers again.

```sh
python3 -m "$m.total" "$p/results/test.tsv"
python3 -m "$m.total" "$p/results/test.contrast.tsv"
python3 -m "$m.total" "$p/results/test.start.tsv"
python3 -m "$m.total" "$p/results/probes.tsv"
python3 -m "$m.compare" "$p/results/test.endings.tsv"
```

The first table has an available row for denominators. In that table the wins
and losses compare Strong with the writer on that row. In the follow-up tables
any stored paired counts use the focus method described there. Giving the
compare program an explicit metric and baseline appends a separate sign count
comparing **the row method against the named baseline**.

## Follow-up replays

- [Independent checks](checks/) of the implementation and studies of when to
  restart an alignment.
- [A shared word with different continuations](senses/) on the original ledgers.
- [Reading proposed changes in reverse](reverse/), including another set of
  masked judgments.
- [Using different books to find origins](books/).
- [An earlier occurrence as another origin](repeat/), followed by
  [word endings learned at the letter level](repeat/roles/) and
  [controlled ambiguity](repeat/roles/twins/). Then try
  [one changed word](repeat/roles/pivot/) and
  [the same words in two orders](repeat/roles/pivot/order/). Run these five in
  order for a full replay.
