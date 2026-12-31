# Reproduce the commitment comparison

From the repository root, after the
[column ledgers](../../mutual/columns/reproduce.md) and
[live reader](../README.md) are available:

```bash
set -e
a=ai/training/prose/opening/interior/live/rollout
m=ai.training.prose.opening.interior.live.rollout
sha256sum -c "$a/plan.sha256"
sha256sum -c "$a/before.sha256"
python3 -m unittest "$m.test_rollout"
for s in dev test
do
    python3 -m "$m.batch" "$s" > "$a/$s-write.txt"
    python3 -m "$m.report" "$s" > "$a/$s-report.txt"
    python3 -m "$m.audit" "$s" > "$a/$s-audit.txt"
    sha256sum -c "$a/$s.sha256"
done
```

The extra file in `tmp/symbols/prose/opening/interior/live/rollout` is
`$s.table`, one sorted record of 33 little-endian unsigned 32-bit integers per
double tie. The request number and two support lengths come first. Next are the
selected six-position replies for `pair`, `prefix`, `common` and the earliest
outside co-leaders on the same particular branches of `pair` and `prefix`. The
last two are meaningful only for partial agreement. Replies include zero padding
from End in the ledger. All remaining decisions come directly from the original
literal votes and sparse overrides.

In each `panel`, `n` includes all first positions through End. The length counts
`n2` through `n24` require that many real positions. `nEnd` counts paragraphs
where End is available within 24 and `pages6` counts articles with at least one
qualifying six. `through6` and `through24` count exact agreement through the
limit or earlier End. `exactEnd` restricts to End reached within 24.
`another_call` and `another_double` count requests that make at least one
further decision or encounter another double tie before the first error
(including that final decision). The four `pair` comparison columns count exact
sixes gained, lost and articles with positive and negative net change when
replacing **that row** with `pair_shared`. The `prefix` columns use
`prefix_shared` instead. No change in other positions contributes.

In each `local` block compare just one position. `cross` compares the first
unsupported position after jointly supported words. `inside` compares the last
supported position for initial partial agreements of at least two. `complete`
compares the last position of a complete agreement, including a terminal End if
present, provided there was a preceding word. Each block requires the exact
preceding positions. The `_first` subset requires the first double tie per
article. `real` excludes the cut before End. `sole_site` counts fresh decisions
with a single remaining literal witness. Gains and losses are for the named row
against the earlier alignment proposal `old_g`. `other` counts fresh choices
distinct from both `old_g` and the earliest outside literal `old_d` agreeing up
to the boundary.

The live check uses two openings apiece for each observed initial support length
in each of `pair` and `prefix`, together with sixteen evenly spaced double ties.
It compares all requested policies through 24 or an earlier stop. `calls` counts
decisions reproduced on the same path up to the first error. `post_error` counts
additional decisions only in the live writer.
