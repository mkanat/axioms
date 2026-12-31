# Check the tie fallback

Use the [opening files](../../reproduce.md), original
[transfer](../reproduce.md), 2023
[opening reconstruction](../../../../recurrence/interior/reproduce.md) and
[One comparisons](../../../../recurrence/single/README.md). From the repository
root with Python 3.14 and C++20, allow 0.3 GiB of extra disk for the local
tables and override files.

```sh
set -e
a=ai/training/prose/opening/interior/resolve
t=tmp/symbols/prose/opening/interior/resolve
p=ai.training.prose.opening.interior.resolve
sha256sum -c "$a/plan.sha256"
sha256sum -c "$a/before.sha256"
python3 -m unittest "$p.test_resolve"
for s in dev test
do
    python3 -m "$p.run" "$s" --earlier
    python3 -m "$p.report" "$s" --earlier > "$t/earlier/$s-report.txt"
    cmp "$t/earlier/$s-report.txt" "$a/earlier-$s-report.txt"
    python3 -m "$p.run" "$s" > "$t/$s-write.txt"
    python3 -m "$p.report" "$s" > "$t/$s-report.txt"
    cmp "$t/$s-write.txt" "$a/$s-write.txt"
    cmp "$t/$s-report.txt" "$a/$s-report.txt"
    sha256sum -c "$a/$s.sha256"
done
sha256sum -c "$a/earlier.sha256"
```

## Verification

[The writer](run.py) joins the prior decisions and the One ledger by physical
request address. Each earlier opening on 2023 development is reconstructed both
ways. The active tables, including all votes used here and all replies, must be
byte-identical. The 2023 test uses the original layout. Neither calculation
reopens the choice of the training anchors.

On the 2026 paragraphs write the five new [override files](../../../files.md) by
copying the original overrides outside active ties. Omitting a request means
keeping One. In the `both_` runs an active request is included only when One's
whole vote also tied. The new files use exactly the same literal ledger. The
[scoring pass](report.py) checks every included record and all omissions. On
both collections it checks all four earlier sets of hits on the original active
openings.

- Add the changes on the active ties to the previously published Edge counts for
  all cuts. For 2023 take Edge from the `one longer_return all` row of the
  [single-site reports](../../../../recurrence/single/README.md).
- On the new paragraphs run the [common scorer](../../../score.cpp) on the five
  files. Require equality between its totals and the projected changes over all
  cuts, overlap-screened cuts, first and later paragraphs and unobserved sixes
  at all five horizons.

## Counts

The `.table` file records active ties only, with 41 little-endian unsigned
four-byte integers apiece. Fields are request, paragraph, cut, L, C length,
number of votes per co-leader, earliest winner's return step (six if absent), W,
number of suffix sites, most supporters of any one literal continuation, and
One's whole tie flag. Five zero-padded continuations of six positions follow for
One, Edge, Tie, unpositioned Mass and reversal.

- `all-cut` gives the population totals. `one` uses the continuous writer
  everywhere. `keep` uses it on active ties and keeps the earlier Edge on the
  other cuts. `both_edge`, `both_tie`, `both_mass` and `both_reverse` differ
  from `keep` only where both whole votes tied.
- Each `panel` summarizes active ties only. Row counts give hits at the first
  position including End, two, three and six real positions and all the way
  through six or an earlier End. Changes, gains, losses and article signs follow
  for the six-real and then first-position tasks. Comparisons are against `keep`
  unless a pair is named. In a pair the first five counts are those of the first
  named method.
- `first_page` and `first_both` precede the length check. `single_site`,
  `sole_winner` and `both` partition the active set according to the continuous
  vote. `all_once` and `multiple` use support per leading proposal in the
  alignment. `whole_tail` means `|C| = W`. `longer` means `L > W`. `return` uses
  the winner from Edge.
