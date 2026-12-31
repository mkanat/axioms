# Independent checks and table guide

Use the [parent replay](../README.md#replay), including the
[Exact first ledgers](../../structure/reproduce.md), the
[exposure lookups](../../checks/exposure/README.md) and the
[full training paragraph indexes](../../../corpus/articles/README.md). The
exposure search on the original requests was independently checked by a
sequential read. This audit uses those outcomes for X and the reference. For P
it uses the separate `.replay` search in the Exact first study. Every decision
about an opening was already fixed. The breakdowns are follow-ups on previously
inspected splits.

## Running the checks

We used CPython 3.14 on Linux with little-endian four-byte unsigned integers.
The checks use the standard library. Run the commands sequentially. Most of the
working memory is shared read-only data. Allow at least 12 GiB for comfortable
access to the large indexes, plus about 5 MiB of working space beyond the parent
files. Access to cold indexes can take substantially longer. Start at the
repository root.

```sh
set -e
d=tmp/symbols/recurrence/single/checks
mkdir -p "$d"
python3 -m unittest ai.training.recurrence.single.checks.test_votes
for split in dev test
do
    for step in literal verify effects events issued boundary
    do
        python3 -m "ai.training.recurrence.single.checks.$step" "$split"
    done > "$d/$split.txt"
    cmp "$d/$split.txt" "ai/training/recurrence/single/checks/$split.txt"
done
sha256sum -c ai/training/recurrence/single/checks/results.sha256
python3 -m ai.training.recurrence.single.checks.trace test 219/10 2743/9 26819/14 28752/9
```

The [trace](trace.py) takes pairs of zero-based row and visible length. The
first line gives page ID after row and length. The training lines give page ID,
training row and cut. Text after each bar is the answer in that source. The
description below refers to the [development](dev.txt) and [test](test.txt)
reports.

## Which records were checked?

1. [Literal ballot](literal.py). Number requests by counting the words in
   preceding pages. Take the proposed suffix width W from the
   [One ledger](../../../prose/files.md#literal-decisions). Rebuild the query
   from the original prompt. For each distinct suffix find the least frequent of
   its contiguous triples. Read **every** occurrence of that triple from the
   training index and verify the rest on both sides. Every eligible W is at
   least three. Reject the width if any of the preceding words in these requests
   extends any training match. This also excludes all longer matches. Count all
   the following strings in text order, stopping at six or including earlier
   End. Compare occurrence count, vote total, tie flag and winning address to
   the recorded One decision. Save the final address supporting a maximal vote
   in `.reverse` for a tie check. The file has one unsigned integer per eligible
   cut. The report distinguishes positions counted once per distinct suffix from
   positions counted over every ballot.
2. [Evidence](evidence.py). Read the original text and spellings, including
   unknown words, and locate lead paragraphs by article boundaries. Check each
   One origin against the visible suffix. For the two aligned winners at every
   eligible cut, read their original training positions. Verify the common left
   and right positions and L, find the first complete Y starting in the six
   available places in the training continuation if one exists, and spell out
   all three replies again. Check that `.seen` and the final position's recorded
   One width agree on training-lead exposure of each eligible reference six.
   This uses the final position of the **reference** during scoring only. The
   check recovers winners from aligned addresses. The
   [separate audit](../../structure/audit.py) also samples the elections behind
   those addresses.
3. [Score check](verify.py). Count next, two, three, six and through End from
   the raw words and variable-length replies. Recompute the primary rule in all
   nine panels, plus `issued`, `issued_clear` and `first_page` for `exact`,
   `literal`, `after`, `match`, `longer`, `return`, `shared`, `chosen_literal`
   and `chosen_after`. Require agreement with all 24 counts in each of these 36
   rows. The check uses no compact response stream or encoded held-out text from
   the parent's replay. It shares the immutable training index and the proposed
   One widths and addresses. It redoes full literal elections only on eligible
   positions.

## Additional counts

[Paired rows](effects.py) require six real reference positions. `move` always
means the aligned moving reply on that sample, even in a group such as `keep`
where the primary rule actually uses One. Columns headed `gained` and `lost`
give Move-only and alternative-only matches on the same cuts. `up` and `down`
count net positive or negative pages. `hit_pages` and `strings` refer to exact
Move matches. `reversed` uses the last supporting position for One, leaving the
order of the aligned votes unchanged.

- `eligible` tries all aligned replies. `switch` uses the cuts chosen by the
  primary rule, even where the answer stayed the same. `single_site` means One
  had exactly one training occurrence. `untied_aligned` excludes ties for both
  aligned votes. `untied_all` excludes ties for One too.
- `L` groups compare aligned positions with W. `literal` or `return` in these
  group names describes whether the winning moving vote uses X. `P.exact` means
  that an aligned observation supplied P in full. `elsewhere` means P had an
  occurrence in training but none at an eligible site. `absent` checks every
  training paragraph.
- `step` compares the location at which After or Move would write X. `same` and
  `different` require both to return X. `neither` excludes both. `move_only` and
  `after_only` identify just one proposal to return X.
- `return.part` gives truncated Xs. `whole` requires all of X to fit. `tail`
  also requires room for a further position. `width` compares the length of X
  with that of the first Y supporting the moving vote. For X itself `familiar`
  means the entire phrase occurred, `combination` means its members but not the
  full phrase occurred, `transmitted` means at least one previously unseen
  spelling appears in the proposed reply and `unwritten` means such a spelling
  occurs only in the truncated part.
- `clear` excludes leads found wholly or in runs of 32 or more tokens in any
  training paragraph. `new` requires an absent **author six**. `PX.absent`
  requires each of the visible portions P and X to be absent. `first` takes the
  first eligible alignment, switch or return per page, or first cut per proposed
  return event, before these screens.

[Event rows](events.py) use only proposed returns with six real reference
tokens. `cuts` includes all qualifying occurrences. `hits` counts successes.
`strings` counts distinct reference sixes in that row. `places` are pairs of
page and absolute proposed start. `events` distinguish widths at the same place.
`X` and `first_donors` count distinct opening phrases and training pages
supplying the first supporting site. The final six columns count events with
exactly one through six cuts, or one through six hits for the success rows. The
same event can have both whole and truncated proposals.

[Issued rows](issued.py) use the **writer's six** for the novelty decision,
including cuts with fewer than six reference positions. A six-position reply
without a transferred X occurs at its literal donor. For every switch where
either winning training site has a return, query both complete sixes excluding
End. Map spellings separately into each of four article indexes. Start the
triple search with the least frequent final Mass. Once a triple has 32 or fewer
sites, check those sites directly. Otherwise use the rarest triple. Every
positive result requires the entire six. We also tried always selecting the
rarest triple. All 21,618 development and 21,137 test queries gave identical
addresses or absences with both procedures. Compare all overlapping queries with
`.seen`. The `.witnesses` file gives the six IDs, the first matching index
number and the starting token position in that index or two negative ones for
absence. `checked_previously` counts distinct queries also in the earlier
`.seen` set. `issued` counts new replies including duplicates, `distinct` counts
their different strings and `six_left` counts those with at least six real
reference positions. `same` and `different` require both replies to be novel.
`alone` requires just the named one to be novel.

[Boundary rows](boundary.py) keep cuts where the primary rule and the simpler L
≥ W comparison choose different writers. The two writers can still produce the
same reply. Here gains and losses compare the primary rule with the simpler
rule. `first` and `first_different` take the first different choice of writer or
of reply on a page before requiring six real reference positions. `new` and
`familiar` check the author's six against all training paragraphs. `untied` here
requires untied votes for One and Move. The last two columns give the smallest
and largest net change on one page.
