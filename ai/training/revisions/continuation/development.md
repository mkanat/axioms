# Rehearsal with the full training archive

The earlier [small rehearsal](design.md#development-history) split development
itself. This second run used all 6,145,904 training lead pairs to answer on the
entire development partition. None of the development figures is a separate
confirmation. The [results](README.md) use a different partition.

The [input digest](results/dev/input) identifies 62,713 pages. Of these, 32,748
were unchanged after case folding. The writer saw the entire earlier lead and a
prefix of the later one. We recorded the
[decisions](results/dev/decisions.sha256) before counting answers. No method,
constants or selection criteria were adjusted on the basis of these scores.

## Exact positions

| Comparison                             | Opportunities |  Baseline | Positional |
| -------------------------------------- | ------------: | --------: | ---------: |
| Next, including End                    |     3,293,444 | 2,950,889 |  2,953,164 |
| Six real positions                     |     2,918,002 | 2,290,579 |  2,304,673 |
| Six after any visible difference       |     1,284,739 |   784,649 |    798,743 |
| Six after the first visible difference |        28,274 |     2,806 |      6,141 |
| Six at an eligible vote                |       119,606 |     9,399 |     23,493 |
| Six at a page's first eligible vote    |        24,095 |     1,574 |      5,565 |

[Next](results/dev/intervals.tsv) uses column votes.
[Six](results/dev/scores.tsv) uses whole replies. On the eligible sixes the
[literal vote of the same donors](results/dev/origins.tsv) got 11,125. Only
transferring positions after picking a literal winner got 21,744.
[Paired donors](results/dev/arms.tsv) selected by the current side and gap alone
got 21,643. Moving the return one position farther got 5,164.

Of the 70,525 eligible targets absent from both training lead streams, the old
lead and the visible opening, [3,981](results/dev/novel.tsv) were answered
exactly. Requiring ten letters and excluding any match inside the same
paragraphs after stripping nonletters reduced this to 647 exact answers on
48,772 targets. The 647 answers came from 533 pages.

The [larger literal archive](results/dev/external.tsv) supplied 10,214 exact
sixes on all 119,606 eligible openings. Requiring absence as a token sequence
there, in addition to the letter check within the lead study, left 605 exact
paired answers on 46,145 targets. This screen necessarily removes every literal
hit at six. At **one** position on these same questions, the larger archive's
column vote was better, 17,192 to 15,483.

The [linked exchanges](results/dev/paths.tsv) suggested an old displacement on
13,750 sixes without any direct exchange in the lead table. They got 219,
against 182 for always consuming one old word. The main positional writer got
2,392 on this subset.

## Longer writing

At the first visible difference, 26,461 pages still had twelve words to go. The
[positional writer](results/dev/draft_pairs.tsv) got 4,372 exactly against 1,834
from the baseline. Allowing just one paired ballot got 4,343. Keeping the chosen
source through the remainder of the draft got 4,354. On the 16,420 pages with 36
real positions ahead, the same four writers got 1,631, 655, 1,628 and 1,599
respectively.

[Adjacent repetitions](results/dev/long.tsv) appeared 948 times in the 29,397
positional drafts at these first visible differences. The baseline repeated 944
times and the author's supplied text only 18. This includes a block crossing the
cut.

See the [column definitions](tables.md) and [audit](results/dev/audit.tsv) for
the other counts.
