# Recreate the paired text and the checks

Run at the repository root with the 2023 [lead](../README.md) and
[article](../articles/README.md) files, the 2026 [prose](../links/README.md)
files and both lookup directories in `tmp/symbols/`. The dates step also needs
the pinned 86 complete source files used to build the 2026 prose. It reads
columns for physical row, page, revision and date only.

These runs used Python 3.14.11, g++ 16.2.1 with C++20 and DuckDB 1.4.4 for that
one projection. The standard-library tests also run with Python 3.12. Unicode
case and alphabet tables can vary with Python. The exported text itself is taken
directly from the already tokenized input files. No model files or external
services are used.

## Check the shared procedures

The [joint record](release.sha256) gives checksums of the 34 procedure manifests
in this comparison. It was assembled after development and before opening the
revision test. It includes the predeclared follow-ups and the later descriptive
checks. Run these commands at the repository root to verify the listed manifests
and the repository files in their direct entries. This step leaves the large
private files in `tmp/` unopened.

```bash
set -euo pipefail
index=ai/training/corpus/revisions/release.sha256
sha256sum -c "$index"
while read -r digest name
do
    awk '$2 ~ /^ai\// {print}' "$name" | sha256sum -c -
done < "$index"
```

The individual protocols say which files were already fixed before each
development step. A checksum lets the reader detect a different version of a
listed file. It cannot by itself establish when the file was written.

A publication change before the test added the `essential_count` column to the
[spelling study](../../revisions/spell/reproduce.md). Restoring its prior
manifest entry
`301d83020db8b5a96daa3593c64f49d1c3e560954bbb63cc7bcd7433b59b5d21` in the joint
record recovers the initial digest
`686e00f7b353eee07b0245d81ec3eb1ffcda831ddb3491e2803eb482d5bb3303`. Removing the
new column restores the original dependency table byte for byte, including its
empty fields. The [publication check](../../revisions/spell/publish.py) verifies
the original digest. The inference and scoring procedures were unchanged.

## Decisions and tests

[Pairing](plan.md), [review](rubric.md) and [coordinate](location-plan.md) rules
accompany the code digests. The first digest includes the procedure for early
release of first paragraphs. The later two cover the checks and the coordinate
experiment suggested by development results.

```bash
set -eu
d=ai/training/corpus/revisions
w=tmp/symbols/revisions
m=ai.training.corpus.revisions
sha256sum -c "$d"/{pilot,checks,locate}.sha256
python3 -m unittest "$d"/test_*.py
mkdir -p "$w"
```

## Export one partition and check every record

Run the following with `s=dev` or `s=train`. Reserve `s=test` until the writing
rules are fixed. The results and checksum files use the same names for all three
partitions.

```bash
s=dev
python3 -m "$m.prepare" "$s"
uv run --no-project --with duckdb==1.4.4 python -m "$m.dates" "$s"
python3 -m "$m.verify" "$s" > "$w/$s.verify"
cmp "$w/$s.counts.tsv" "$d/results/$s.counts.tsv"
cmp "$w/$s.verify" "$d/results/$s.dates.tsv"
```

[Preparation](prepare.cpp) reads the later paragraphs sequentially, staging them
in blocks in the article order of the earlier corpus. The default block target
is 128 MiB of _earlier_ text. Each complete page stays together. The staging
files are removed block by block as the final results are written. A fresh run
replaces each output file atomically.

The optional `--early` flag to `prepare` publishes the first paragraphs as soon
as the later corpus has been staged. It then repeats their construction from
both full corpora, checks byte digests against the early release and publishes
the complete files. This mode uses the existing 2023 lead files. The comparison
with those files ran on development and training.

[Verification](verify.py) takes a different route. It indexes a 16-byte prefix
of SHA-256 over every later paragraph together with its page and revision, then
streams through the earlier text and all outputs. It checks partitions,
coordinates, source bytes on the earlier side, the independent digest on the
later side, one-to-one pairing, paragraph sizes and margins. It accounts for
absent and empty pages too. It reports differences by the supplied later
modification date. The pages with differences are counted once per cohort. The
`case_only` column counts changed rows equal after case folding.

The raw `$w/$s.dates.tsv` lists individual pages. The tracked
`$d/results/$s.dates.tsv` contains the aggregate check, with no page text.

## Recompute the pairing and withhold spellings

```bash
python3 -m "$m.audit" "$s" > "$w/$s.control"
cmp "$w/$s.audit.tsv" "$d/results/$s.audit.tsv"
cmp "$w/$s.control" "$d/results/$s.control.tsv"
```

The page sample uses the first eight bytes of the SHA-256 of
`revisions/page-check/<decimal page ID>` as a big-endian integer. Keep multiples
of 8 in development and test and of 1,024 in training. [The check](audit.py)
enumerates possible predecessors of each matching Collection directly in Python.
It requires the resulting retained records, including the rival counts, to agree
with the _complete_ evidence table restricted to these pages. It repeats the
assignment with concealed spellings, then compares the resulting paragraph
choices with independent markers.

```bash
python3 -m "$m.locate" write "$s"
python3 -m "$m.locate" score "$s" > "$w/$s.coordinates.tsv"
cmp "$w/$s.coordinates.tsv" "$d/results/$s.coordinates.tsv"
sha256sum -c "$d/results/$s.sha256"
```

The checksum list covers local files including the unshared texts, evidence,
dates and recorded location answers. The
[extension](../../revisions/locations/README.md) checks repeated alignment on
whole partitions.

## Check overlap after scoring

For development and test only, use the existing `.repeats.tsv` files from the
[2026 prose](../links/README.md) and paired counts for the relevant partitions.
Development comparisons open their own and the training counts. The
[additional check](overlap-plan.md) does not supply any information to the
writers.

```bash
sha256sum -c "$d/overlap.sha256"
python3 -m "$m.overlap" "$s" > "$w/$s.repeats.tsv"
cmp "$w/$s.repeats.tsv" "$d/results/$s.repeats.tsv"
```

Rows are complete later paragraphs, with `train` the union of either training
snapshot, `dev` the separate 2026 development comparison for test only and `any`
the larger union. The last two columns give the respective complements of
`train` and `any`. The
[construction audit](../../revisions/locations/construct/observations/reproduce.md)
joins these labels to the fixed decisions.

## Reproduce the development review

```bash
python3 -m "$m.review" publish
sha256sum -c "$d/results/review.sha256"
python3 -m "$m.review" score > "$w/review.tsv"
cmp "$w/review.tsv" "$d/review.tsv"
```

This rebuilds both the blinded packet and its separate key, then grades the
saved ballots. The packet supplies text and item numbers only. The key
identifies the sampling frame and page and paragraph coordinates. A new reader
should receive the [instructions](rubric.md) and `$w/review/packet.tsv` without
the key or ballots.
