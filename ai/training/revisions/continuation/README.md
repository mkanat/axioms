# Continuing a partially revised paragraph

Suppose an older paragraph says `the road crosses the valley near Pine Ridge`.
Someone now writes `the road crosses the upper`. Should the next word be
`valley`? Should anything first be added or removed? The writer sees the whole
old paragraph and only the new opening.

[Similarity from Symbols](../../../symbols.md#position-vs-mobility) separates a
position observed once from evidence about where a symbol can occur. Here the
**Mass** is a case-folded word or punctuation token. Consecutive Masses can be
treated as a **Collection**. By comparing two versions of many pages, we can ask
which relative positions survive a change. The test concerns **Mobility** across
versions. The association between occupants of a changed interval also offers a
limited test of
[reciprocal learning](../../../symbols.md#a-recursive-process-for-learning).

## What the writer observes

We used every [paired English Wikipedia lead](../../corpus/revisions/README.md)
available on both sides of the November 2023 and 2026 exports by page ID. This
includes identical paragraphs and leads with little apparent connection.
Extraction and formatting can change too. An observed difference need not
represent a human edit. The writer receives neither the page ID nor any
indication of when or whether anything will change.

The [training archive](results/train.input) contains **6,145,904 pairs**,
305,763,833 old and 321,479,958 current positions, and 4,029,659 distinct
Masses. A new spelling keeps its identity even if absent from both streams.
There is no preloaded dictionary, grammar or fitted model.

- **Base.** Find the longest ending of the opening that occurs in the old
  paragraph. Continue at the occurrence nearest the same distance from Start.
  When the last word has no match, take a literal vote from current training
  leads sharing a longest ending. If that also fails, continue from the last
  ordered match to the older paragraph.
- **Paired.** Align identical Masses in order, preferring adjacent matches.
  Measure the gap from the last matched position to the cut. With no old
  occurrence of the latest Mass and a gap of one through six, look for training
  cuts with the same gap, latest current Mass and next old Mass. Keep those
  agreeing farthest outward on both sides. Otherwise retain Base.
- **Vote.** A training witness may show that after adding a few words the
  paragraph resumes at some position relative to its own last old match. Replace
  that part of its reply by the relative positions, then count. This lets
  witnesses with different literal words agree. Read the chosen positions in
  **this question's older text**. The [design](design.md) gives the precise
  matching limits and tie rules.

In the road example, a witness with another town can vote for resuming at
`valley`. Pine Ridge then comes from the question. Try this constructed
[example and actual cases](examples.md) or [run the writer](reproduce.md).

## Reserved results

At the first visible difference in a new paragraph,
[transferring where to resume](test.md) recovered 6,205 of 28,088 six-position
endings, against 2,852 for Base. Given enough text to continue through 36, the
same comparison gave 1,623 against 671 of 16,200. Using the positional vote just
once gave 1,617. The old version was supplied throughout.

## Study records

Read the [plan](plan.md), [additional checks](checks.md) and
[masked comparison](reading.md). The [code and plans](before.sha256) were fixed
before opening test pairs. The [development rehearsal](development.md) uses the
entire training archive. [Reproduction instructions](reproduce.md) and
[table definitions](tables.md) cover the recorded counts.
