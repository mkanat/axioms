# When should a writer move a Collection?

[Development example](development.md) · [Plan](plan.md) ·
[Reserved tables](tables.md) · [Evidence and audit](STATUS.md)

We gave the writer the earlier paragraph. It had to find the positions itself
and decide whether to make a change. **It could sometimes predict a local
movement. Over whole paragraphs the best evidence was for leaving nearly
everything alone.** These are the results on reserved pages.

## What can move and what actually moved?

We looked for cases in which two intact Collections X and Y reversed their order
between editions. The words between or around them could change. Those
observations suggested where other Collections with the same visible forms could
go. We counted how many training pages with the old positions exhibited the
change. This includes pages that offered the opportunity and stayed as they
were. The main rule required more than half the pages to support the change and
could edit at most one interval.

| [Majority rule](results/summary.tsv) | Eligible rows | Proposed edits | New interval present | Old interval present | Whole paragraph gained | Whole paragraph lost |
| ------------------------------------ | ------------: | -------------: | -------------------: | -------------------: | ---------------------: | -------------------: |
| First paragraphs                     |        62,581 |            175 |                   96 |                   43 |                     28 |                   27 |
| Matched paragraphs                   |       318,821 |            180 |                  100 |                   44 |                     45 |                   31 |

A local match includes the two positions on each side. The full paragraph must
match throughout, even if another change occurred elsewhere. The first row is
primary. The second already selects paragraphs that retained much of their
wording. The panels overlap.

- The primary writer recovered 32,538 full openings against 32,537 by copying.
  Letting any witnessed move suffice changed 60,048 openings, recovered 121
  changed paragraphs and spoiled **30,256** correct copies.
- Keep the first majority proposal for each distinct exchange and the full gains
  and losses are 14 and 14 for openings, 21 and 22 for matched paragraphs. Only
  12 of 175 proposed opening interiors were absent from both training snapshots,
  even ignoring case. Four matched locally and six retained the old interval.
  [Repetition](results/robust.tsv) and [novelty](results/novel.tsv) both matter.
- Relearning from movements which alone accounted for the entire paragraph gave
  41 gains and 36 losses on openings. [This further rule](plan.md) came from
  development. None of these counts establishes a general benefit in complete
  paragraphs.

## How one change can teach another

The [neighbor study](neighbor/plan.md) discovered a recurring change from
`a X Y` to `an Y X`, along with crossings that kept `a`. Three frequent
beginnings of X were `former`, `retired` and `professional`. From the new first
word of Y, look back one position on other training pages. Where the two
predecessors tie, use the beginnings of other spellings as a further origin.

Of 978 [proposed moves](results/neighbors.tsv), just 76 had exactly one of the
two new arrangements in the later paragraph. The writer chose the correct
predecessor in all 76. Using the same pair of moving expressions gave 75. The
original arrangement survived in 628 cases. Correctly choosing `a` or `an` once
a movement is assumed hardly answers whether it should happen. A
[separate lookup](results/lexical.tsv) on the first occurrence per spelling got
9,460 of 9,513 predecessors right. On the 370 spellings without direct evidence
it got 355, compared with 294 for the more common predecessor.

## Does the extent of a name give its range of movement?

Two independent sets of reserved paragraphs gave different answers. In 2026
plain prose, the writer predicted a boundary before seeing links. Of 1,327
proposals, 526 began at a linked expression. Looking also at how expressions
occur near Start and a recurring following word (`is` or `was`) recovered
**410** link ends against 339 from a run of capitals. The rule learned from
movements got 259. On the earlier 978 proposals, using the longer expression
recovered **43** bounded movements against 76 from the movement rule, and 18
whole paragraphs against 38. The [wrong-distance example](neighbor/example.md)
shows how this can happen.

Reciprocally checking the two words that would follow X after the move recovered
350 link ends and 69 movements on the respective sets. Compared with the
original movement rule, this gained 109 link ends and lost 18 but gained zero
movements and lost seven. The [link](results/scope.tsv) and
[movement](results/travel.tsv) checks favor different boundaries for different
uses of a Collection.

## What if X and Y are paragraphs?

Within the [matched part of each document](documents/plan.md), only 267 of
261,720 adjacent sites reversed. The majority rule proposed three swaps on
42,035 eligible pages, one of which matched locally. Even the forced choice that
found 104 local swaps retained the old order at 41,732 of its proposed sites.
[Counts by document](results/documents.tsv) leave very little evidence for
deciding to reorder a new page.

The [forecast seal](issued.sha256) covers all ten files. We completed the
mechanical checks and omitted the planned blind readings and individual example
replays. These outcomes measure correspondence with later editions. They do not
tell us whether the prose improved.
