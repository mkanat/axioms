# Repeat the location experiment

Prepare the two text directories, the page lookup tables and the
[paragraph check](../../corpus/revisions/reproduce.md) first. The writer reads
the original tokenized 2023 and 2026 text on shared pages and does its own
pairing after masking. The unmasked correspondence table, date fields and link
annotations are never opened by the writer.

## Run one panel

Use Python 3.12 or later and g++ with C++20. The reported results used Python
3.14.11 and g++ 16.2.1. The following commands run at the repository root.
Repeat with `scope=leads` for first paragraphs and `scope=pilot` for the
original development rehearsal. Reserve `s=test` for fixed methods and run only
`full` and `leads` there.

```bash
set -eu
s=dev
scope=full
d=ai/training/revisions/locations
m=ai.training.revisions.locations
w=tmp/symbols/revisions/locations/$s/$scope
r=$d/results/$s/$scope
sha256sum -c "$d"/*.sha256
python3 -m unittest "$d/test_locations.py"
python3 -m "$m.write" "$s" --scope "$scope"
python3 -m "$m.interval" "$s" --scope "$scope"
python3 -m "$m.score" "$s" --scope "$scope"
python3 -m "$m.interval_score" "$s" --scope "$scope"
python3 -m "$m.explain" "$s" --scope "$scope"
python3 -m "$m.replay" "$s" --scope "$scope" --every 1
python3 -m "$m.check_intervals" "$s" --scope "$scope"
python3 -m "$m.check_pages" "$s" --scope "$scope"
sha256sum -c "$r/local.sha256"
for name in scores rounds interval-scores interval-rounds effects pages
do
    cmp "$r/$name.tsv" "$w/$name.tsv"
done
```

The interval comparison followed the initial development rehearsal. Its
[plan](interval-plan.md) records which development observation motivated it. The
[individual removals](interventions.md) followed the aggregate development
results. With the methods frozen, both writers can run before either scorer.

## Verify the division of information

[Request construction](write.py) conceals the same case-folded spelling families
on both sides, then selects paragraphs by visible evidence only. The `requests`
file has one row per earlier paragraph with at least one eligible query. The row
contains only integers.

1. Earlier row, later row or −1, strict-match flag.
2. Counts of earlier tokens, later tokens, queries, unique origins, triple
   origins.
3. Earlier and later token arrays, both using the same **local** positive
   integers for visible spellings. Zero forbids matching at a concealed
   position. No mapping to the original text is included.
4. Earlier query positions followed by pairs of earlier and later coordinates
   for each unique origin and each triple center.

[The main program](locate.cpp) sees this file alone. The strict flag and row
addresses pass through to its output. It writes `positions`, one line per query,
with the earlier row, query position, later row, strict flag, initial number of
origins, productive rounds, additions in round one, two and later, and 28
integer answers in [method order](write.py). Minus one means no answer. The
[second writer](interval.py) reads only the same masked file. It writes
`intervals` in its own method order, including the two ordinal answers as a
check. The [paired scorer](interval_score.py) requires matching addresses and
both ordinal predictions on **every** query, even those not chosen for scoring.

[Python replay](replay.py) reconstructs the C++ answers, including ties,
conflicts and intermediate counts, from the masked request file. The
[independent interval check](check_intervals.py) groups unpaired occurrences by
neighboring pair identities in each version separately. It must reproduce the 18
interval columns for every question. The [page check](check_pages.py) reads the
scored questions alongside the original words. It verifies masking, question
eligibility and exact hit and attempt totals for all methods, then checks
positions shared with the [earlier audit](../../corpus/revisions/checks.md). The
date table is used here only to break out counts after writing.

The [tests](test_locations.py) include explicit multi-round dependencies,
missing paragraphs, crossing origins, hidden positions and 350 deterministic
synthetic pairs. The [examples](examples.md) show how to inspect particular
decisions after publication.

The complete outputs and the numeric `removals.tsv` ledger stay local. Each
scope's `local.sha256` covers them. The smaller tracked tables give all totals,
including wrong answers and losses.
