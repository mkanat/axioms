# Reading the continuations

Exact wording is just one possible test of a continuation. When the two writers
disagree, which passage reads better after the visible prefix? Which fits the
earlier subject and the information supplied? The following masked comparison
supplements the [registered exact counts](plan.md). Its design was added while
issuing development replies. All selection and scoring rules precede access to
test questions.

## Sampling

Use the first opening on each page at which the main positional vote both
applies and changes the six-position reply compared with the simple baseline.
Take the self-generated drafts `marked6` and `base6`. Keep a complete older lead
of at most 120 tokens and a visible opening of at most 90 tokens. Require six
real positions from **both writers**. The author may have written any amount
after this cut.

Choose up to 16 distinct pages in each of three disjoint groups, using only the
already issued proposal and evidence available independently of the unrevealed
continuation.

1. **Straight.** The positional vote returns immediately to the older lead.
2. **Join.** The positional vote supplies extra literal material before the old
   positions. The first six proposed words do not occur as a whole in either
   training lead stream, the supplied older text or the visible opening.
3. **Literal.** The paired vote keeps all six words literal without transferring
   any position to the older text.

Other mixtures of literal and old positions are excluded from these main groups.
For the separate **calibration**, draw another 16 pages from all remaining
eligible questions, including such mixtures. Compare the actual published
continuation against `base6` or `marked6` on alternate pages in this draw.
Preserve even cases of exact equality. The [sample generator](packets.py) fixes
membership and assignment before looking up any author's continuation.

All draws use ascending SHA-256 of the ASCII string `continuation/task/page`,
substituting the task and decimal page ID. Use `study` for the three main draws
and `calibrate` for the calibration. Within each group order by `direction` and
put the principal candidate on side A for the first half and B for the rest. The
principal candidate means `marked6` in the three main groups and the author on
the calibration items. The other reader sees the exact opposite sides. The
separate orders are given by `reader1` and `reader2`. All five strings here are
literal salts.

## What the readers see

Each of two fresh agents receives the same short [reading instructions](read.md)
and one file of anonymous numbered comparisons, with only the earlier paragraph,
visible opening, and two proposed continuations. Supply at most 18 positions per
choice, showing End only when the text ends earlier. Show the same case-folded
tokenization throughout. Isolate readers from one another and from code, page
URLs, method labels, the question key and other author answers. Ask for flow,
continuity, overall choice and a short reason on each item.

The readers are artificial and may share prior knowledge. Repeating text from
the supplied paragraph can make an answer attractive. Either passage may contain
changed or invented facts. These judgments can help locate broken joins or topic
changes. They cannot prove factual correctness, equivalent Meaning, or
preference among people who would use a writing assistant.

## Scoring

Record A, B, T for equal quality or U for insufficient evidence. Score
preferences separately by reader and axis. `preferences.tsv` uses `preferred`
for the count choosing the principal candidate and `control` for the count
choosing its rival. The credit column gives `(preferred + (T + U)/2)/n`. Keep
ties and uncertainty visible. The `pair` rows count exactly matching judgments
in each column after reversing sides for the second reader. `same` includes
agreements on ties and uncertainty. `opposed` counts direct A-versus-B conflicts
on the same alternative. Side counts and credit are only defined on
single-reader rows.

`readings.tsv` retains the item numbers for each reader, the principal
candidate's side for reader 1, the two original judgments, and page provenance.
The `actual6` and `actual18` fields give which of the two original writers
matched the author's exact continuation through the displayed width, or
`neither`. They do not determine sample inclusion. `equal` flags identical
displayed choices on the calibration items.

Interpret each sampling group separately. The pooled `writers` rows give equal
representation to the three constructed groups when each reaches 16 items. This
is a deliberate mixture, without any claim to represent natural writing
frequency. The two answers on one page are paired. Two readers of the same item
do not count as two independent page observations.

## Recreating a masked comparison

After [writing and checking](reproduce.md) the frozen test drafts, run

```bash
python3 -m ai.training.revisions.continuation.packets --split test
```

Use `tmp/symbols/revisions/continuation/test/blind/{1,2}/input.tsv` and the
rubric with independent readers. Collect each `answers.tsv` without sharing the
other reader's packet. Then run

```bash
python3 -m ai.training.revisions.continuation.reading --split test
```

The [scorer](reading.py) verifies both packet digests, the key digest, the
opposite side orders and one response per actual question before joining to the
key. The questions and key are reproducible from the writing archive. New
readers can of course give different judgments.

After responses arrive, archive them separately before creating any fresh draw
in the same folder. The packet writer refuses to associate existing answers with
newly generated questions. The six-token eligibility test applies to the two
generated texts only. A visibly shorter authentic passage can therefore give an
unintended clue on the calibration items.
