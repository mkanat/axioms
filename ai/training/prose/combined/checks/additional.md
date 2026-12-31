# Additional controls

Run these after the [main checks](reproduce.md) from the repository root. Only
`titles` opens training annotations. No intervention or decision changes in
these checks.

```sh
dir=ai/training/prose/combined/checks
d=ai.training.prose.combined.checks
sha256sum -c "$dir/bound.sha256"
sha256sum -c "$dir/donors.sha256"
sha256sum -c "$dir/references.sha256"
sha256sum -c "$dir/controls.sha256"
python3 -m unittest "$d.test_bound" "$d.test_donors" "$d.test_controls"

part=dev
python3 -m "$d.consistency" "$part"
python3 -m "$d.bound" "$part"
python3 -m "$d.donors" "$part"
python3 -m "$d.direction" "$part"
python3 -m "$d.titles" "$part"
```

Use `part=test` for the held-out comparison. Use `part=dev` with `--pilot` after
each of the last five commands for the small rehearsal. For that rehearsal also
run the independent `python3 -m "$d.bound_pilot"` and
`python3 -m "$d.title_pilot"` checks.

- [Consistency](consistency.py) compares the action bytes and the `panels.tsv`
  counts after the main decision check. The public code 1 covers One and the
  stronger literal reply. A case marked `novel` in those panels refers to
  absence from **training**. Its correct count for sixes must equal the sum of
  `absent`, `P`, `E` and `EP` in our exposure table. The stricter fresh count is
  `absent` alone.
- [Bound](bound.md) tests the necessary conditions for writing by one exchange,
  including the width alternatives. [Donors](donors.md) controls for repeatedly
  selecting the same site, training article or receiving article.
- [Direction](direction.md) checks the reversed pair. In `direction.tsv` the
  `ending`, `article`, `training` and `absent` groups are exclusive.
  `other_in_paragraph`, `earlier_paragraph` and `in_training` can overlap. The
  rows for `back` of one and two compare the writer to repeating the Mass at one
  or two positions before the final visible one. Compare `trial` with `echo` on
  the `active` openings with an available left position. In
  `direction_pairs.tsv`, `up` and `down` count matched examples where only the
  eligible reversal case or only its control succeeded.
- [Title comparison](references.md) uses `titles.tsv` for coverage and
  `titles_controls.tsv` for the two-way comparisons. `any_title` means one
  shared destination key. `separate_articles` requires opposite training article
  parities. `both_replicated` requires both parities for each display at one
  common destination. `x_only`, `y_only` and `neither` refer to existence of any
  observed destination at all. No two missing keys count as agreement. In the
  matched controls `actual_and_hit` requires the indicated reference evidence
  and a correct six on the actual pairing. Forward and reverse refer to the
  order used to choose control partners.

## Reusing the training scan

`titles` runs three stages. `--step requests` writes `title.requests` from the
recorded exchanges, `--step scan` reads the original training labels
sequentially and `--step report` verifies the individual exchanges and compares
the destination sets. The same scan can serve several experiments by sending
each retained training display, destination key and zero-based training article
ordinal to [TitleProbe](title_probe.hpp) in original row and link order. We
checked the shared reader against [the standalone reader](title_scan.cpp) byte
for byte on the pilot and
[listed all pilot destinations independently](title_pilot.py).

The request file contains two unsigned 32-bit counts, then complete displays
padded on the right with zeros to width five, then excluded training article
ordinals. The output `title.matches` uses 64-bit words. Each stores the
one-based display index in the high 32 bits, the destination key shifted left
one, and article parity in the low bit. Repeated identical observations can be
omitted or replayed. Only set membership matters. A zero record introduces the
counts of all examined, qualifying and stored links. Require the first count to
match the corpus total. The standalone run needs no output from another title
experiment.

## Checking only the published tables

The [accounting checks](accounting.py) read no prose or raw response ledgers.
They test agreement across the totals and their partitions, including sources,
word widths, article slots, shifts and alternative positions for restarting.
From the repository root use the following commands.

```sh
python3 -m ai.training.prose.combined.checks.accounting pilot
python3 -m ai.training.prose.combined.checks.accounting dev
```

To verify a new run against the recorded aggregates without publishing any raw
observations, compare each published file to its counterpart in the local
experiment directory.

```sh
part=dev
for file in ai/training/prose/combined/checks/results/"$part"/*
do
    cmp "$file" "tmp/symbols/prose/combined/checks/$part/$(basename "$file")"
done
```

## Limits

Different articles can reproduce content, and overlapping trials are closely
related. A shared occurrence establishes availability. It need not have caused
the decision. Reconstructing the actual transfer from its published donor pins
down an operation the writer performed. Neither copying nor a correct exchange
establishes what a symbol means on its own. The title experiment asks a narrower
question about how other editors used the complete displays.
