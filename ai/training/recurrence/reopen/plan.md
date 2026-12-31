# After the writer has added words

[Changing the origin](../../../symbols.md#3-changing-the-origin) lets us place
zero at the next position, even when we supplied the previous position
ourselves. Does the [opening Collection](../plan.md) still help after several
such decisions? Is it better to keep six agreed positions together, or to
realign after each Mass? Can the resulting process end a paragraph?

This follow-up was designed on development. The parent studies have already
tested short replies on these page splits. Some of their aggregate results were
known when designing this study. Freeze this plan and code after development and
before inspecting test results for the repeated decisions here.

## What the writer does

Use the parent's English Wikipedia introductions, one complete lead per page,
with [the existing split and tokenization](../../corpus/README.md). Every
nonempty prefix is an opening. The input ends at cut q, the number of visible
Masses. Train on the same 6,249,159 leads with 310,334,614 tokens. Count
punctuation as real. End occupies a separate position. A period can be followed
by more text.

Each call takes the entire visible prefix, appends its own decision and applies
the same rule again. Keep all training counts, alignments, tie decisions and
cutoffs unchanged. Only the prefix grows. Stop on End or an unanswered position.

| Writer | Append per call | Rule                                                                                                                    |
| ------ | --------------: | ----------------------------------------------------------------------------------------------------------------------- |
| Whole  |               6 | [Literal suffix](../suffix/plan.md), counting whole replies                                                             |
| Prefer |               6 | [Use Move](../policy.py) if the winning proposal returns the opening X and has at least two votes. Otherwise use Whole. |
| Column |               1 | First Mass of the suffix Column proposal, equivalent to Refresh                                                         |
| Step   |               1 | First Mass of Step at the same decisions where Prefer uses Move. Otherwise use Column.                                  |
| Raw    |               6 | [Closest eligible observations](../structure/plan.md#compare-closer-alignments), voting literally. Otherwise use Whole. |
| Near   |               6 | Same closest observations, counting the return of X as positions in the opening. Otherwise use Whole.                   |

A six-position call can end earlier at End. The one-position writers discard
every uncommitted position of the proposal. In particular Step can write a
literal while Move would return X later. Every call can select a different X
width. Raw and Near use the closest rule unconditionally when eligible.

## Exact runs over all openings

The primary comparison is **Prefer against Whole on twelve real positions**, a
second six-position decision. Report the same comparison after excluding leads
that match training
[in full or over at least 32 consecutive tokens](../../corpus/articles/positions.md)
anywhere in a training paragraph. This screen uses the full reference only in
the report. It excludes any 36-position hit copied as a unit. Compare Step
against Column and Near against Raw, and pair Whole with Column and Near, and
Prefer with Step. The latter contrasts change more than one aspect of writing.

- Count the next position, including End, as a check against the parent. Count
  exact 6, 12, 24 and 36 on all openings with that many real tokens left.
  Separately require the entire remainder and the correct End, with at least 0,
  1, 6, 12 or 24 real positions left. Count abstentions as misses. Give counts
  of openings and pages, including the subset where Prefer invokes Move
  initially and its intersection with the overlap screen.
- For each contrast give gains and losses, page counts with positive and
  negative net change, and extremes of the net change on a single page. Report
  how many gains and losses come **after** exact agreement for the first call of
  both writers, using the longer call for unequal sizes. Overlapping cuts and
  articles about like subjects are dependent observations.
- For each comparison that moves X, count when the writer actually starts
  copying X within the target at or before the first wrong position. Include the
  wrong position itself. Count exact hits among those and how many first copied
  on a later call. This describes coverage on a still-correct history. For gains
  and losses, check whether the first discrepancy between writers occurs on the
  first copied Mass of X in that call.

To calculate exact-run lengths, reuse the existing sealed proposals at each
original prefix. Count correct positions within one call up to the first
mistake, abstention or End. **Only a fully correct block without End** can add
the correct-run length at the next cut. At that point every written Mass agrees
with the reference, so the writer sees exactly the same prefix at the next call.
Backward evaluation of these sums avoids recomputing shared continuations. It
gives no prediction after a mistake. For example, if the first call is right and
the second disagrees immediately, the six-place writer scores six even if some
later words happen to match.

## Independent writing through errors

For each split, select 2,048 pages by increasing SHA-256 of
`reopen/{split}/page/{page_id}`. Select one nonempty cut on each by the
corresponding `cut` hash modulo the page length, counting from one.
Independently rank the remaining pages with some initial Prefer invocation of
Move by the `gate-page` hash. Take 2,048 and use the `gate-cut` hash modulo each
page's number of such cuts to select one in increasing cut order. Hash inputs
are ASCII, digests read most significant byte first. These samples weight pages
equally and use no correctness criteria.

Issue the same isolated prefixes to all six writers, using a fresh numbering of
unseen spellings from the visible words. The writer has the training tables, the
prompts and the alphabetic status of their new spellings. It sees no reference
or remaining length. Continue even after errors to 36 issued positions including
any earlier End, or until an abstention. Replay **every** intermediate prompt
through the original three writers independently. Require identical replies,
suffix widths and X offsets. Check the correct-run calculation at every original
prefix still reached exactly by direct writing.

Measure stops, early and correctly timed End, complete exact endings, and
abstentions including those following a newly written unseen Mass. Record calls
made after mistakes and whether movement occurs, recurs or begins after the
first call. On runs reaching 36 real positions, flag a periodic tail if it ends
with at least three copies of the same 1–12 token Collection, covering at least
twelve tokens.

### When does repetition prove an endless cycle?

For Whole and Column, retain the **ordered spelling of the full longest
supported suffix**. Suppose it has length w. After the same d additions, no
suffix longer than w + d can be supported by three pages. Dropping the d new
positions from each witness would already have supported a longer suffix. Every
shorter suffix can be recovered from the retained text and the new positions.
Two equal retained sequences therefore determine equal votes and equal next
retained sequences.

For Prefer and Step also retain the entire opening if shorter than 29 positions.
From 29 onward retain the first 17 and last 12 positions as well as the full
supported suffix. The opening X has width at most 5, and the two aligned
Collections B and C have widths at most 12. They now fit disjointly regardless
of the interior. The retained state determines every candidate, support count,
tie, substitution and subsequent state. Test equality only at call boundaries
within a single writer, and verify the periodic continuation through the
observation limit. Such a repeat proves indefinite cycling. The 36-position
limit can miss later cycles. Raw and Near compare interiors, so report only
observed tails for them.

## Was a successful continuation already present?

After writing, look for each exact 12-, 24- and 36-token run in the training
leads and in the 3,559,279,376 tokens of all training paragraphs. Require
contiguous case-folded spelling inside one row. Also check the initial visible
prompt. Of the replies absent from all three, count uses of X and cases where
each successive six-token piece occurs in training. Separately do this for
**every** blind reply with twelve real tokens, using its first twelve whether
correct or wrong. Novel spelling alone says little about new constructions or
Meaning.

### Does exchanging one X explain a new exact run?

On development we saw many more new exact twelves with Prefer (1,039) than with
Whole (21). This motivated a further check before studying the test runs. For
the new exact replies that actually copy X, separate multiple invocations,
single partial copies and intervals where the selected X extends beyond the
original opening. For a single complete transfer with X initially visible, write
the opening as `X P` and the exact continuation as `L X R`. Keep L and R in
full, even when produced by earlier or later calls. Only the actual copied
positions can change.

1. At the recorded first supporting training site for that call, is the **whole
   continuation** already there as `L Y R`, with Y that site's own returning
   opening? Other supporting sites may also have supplied it.
2. Is the **opening plus continuation** present as `Y P L Y R` anywhere in a
   training paragraph? Reuse the
   [complete passage search](../structure/search.py), allowing any nonempty Y
   with identical spelling at both positions. Also count matches starting a
   training lead.

Report the intersection and count distinct returns by page, position of the copy
and width of X. These checks measure reuse. They cannot exclude a familiar
pattern with more than one change.

Use short examples to illustrate exact returns, loss of support and cycles.
Examples are descriptive. All numerical conclusions use the complete panels.

## What development showed

Whole and Prefer reproduced 168,920 and 170,994 exact sixes. At twelve the same
writers gave 57,227 and 58,182 on 2,433,583 cuts. Of 1,191 gains, 967 came after
a shared correct six. Step had 963 more correct immediate decisions than Column
but 282 fewer exact twelves. Near had 59,080 exact twelves. The overlap screen
left just 1, 3, 0, 0, 1 and 4 exact runs of 36 in table order. The direct sample
produced 215,991 calls. In its initially selected panel, 29 of 2,048 Step runs
had certified cycles, compared with six for Column.

Of Prefer's 1,039 new exact twelves, 968 involved exactly one complete transfer.
The recorded supporting site already contained all twelve apart from X in 930
cases. In 619 cases the entire opening and continuation occurred somewhere in
training with both Xs exchanged. Count this check separately from whether the
literal sequence of Masses was new.
