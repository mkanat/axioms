# How often did the writer recover this wording?

These are the [fixed main comparisons](plan.md) on test. The
[English files](../../corpus/editions/README.md) keep 17 books apart from
training and development. The figures pool 30 ordered pairs of editions. All
writers use [these procedures](procedure.md). A continuation must match the
exact case-folded tokens of the reference, including punctuation.

## Repeated changes

For 2,921,445 openings at least six real target positions remain. Read the
columns **Strong alone** and **Other alone** as paired wins on those openings. A
success for both contributes to the total for each but to neither win column.
The last column counts the directions in which Strong has more or fewer
successes. The sum may be below 30 because of ties.

| Other writer                                   | Six exact | Strong alone | Other alone | Up / down |
| ---------------------------------------------- | --------: | -----------: | ----------: | --------: |
| Strong                                         |   373,453 |              |             |           |
| Copy at equal position                         |   110,382 |      284,855 |      21,784 |    30 / 0 |
| Align, then copy                               |   237,972 |      171,021 |      35,540 |    30 / 0 |
| Copy at Strong's source cursor                 |   245,895 |      163,534 |      35,976 |    30 / 0 |
| Use only target observations, six at once      |     9,895 |      368,644 |       5,086 |    30 / 0 |
| Use only target observations, one at a time    |     7,545 |      369,544 |       3,636 |    30 / 0 |
| Use neighbors in each edition separately       |   236,448 |      167,340 |      30,335 |    30 / 0 |
| Paired word substitutions                      |   297,423 |      109,175 |      33,145 |    30 / 0 |
| Keep only the initial proposal                 |   265,409 |      140,753 |      32,709 |    30 / 0 |
| Limited to the first change                    |   330,559 |       51,638 |       8,744 |    30 / 0 |
| Literal origins only (Seed)                    |   368,400 |       21,880 |      16,827 |    24 / 5 |
| Realign once (Pass)                            |   373,328 |          978 |         853 |   14 / 15 |
| Realign twice only for the opening             |   367,639 |       20,592 |      14,778 |    24 / 6 |
| Realign twice only in training                 |   373,940 |        1,782 |       2,269 |   17 / 13 |
| Read original prior words throughout           |   370,259 |       17,092 |      13,898 |    28 / 2 |
| Read original prior words after first decision |   371,042 |       13,558 |      11,147 |    28 / 2 |
| Read original and newly written prior words    |   371,631 |        8,497 |       6,675 |    23 / 7 |
| Allow a single eligible position               |   334,349 |       77,513 |      38,409 |    30 / 0 |
| Two positions, let ties go to earliest witness |   349,120 |       37,991 |      13,658 |    30 / 0 |

Strong and Limited differ on 616,632 openings. Strong gains 42,894 exact sixes,
or 1.47 percentage points over all openings. Within a direction, add up the
differences across overlapping openings in one verse before taking the sign.
This gives 18,484 verse-direction pairs up and 3,788 down. Adding within each
whole book gives 434 book-direction pairs up and 53 down, out of 510. These are
breadth checks. Repeated addresses across directions and the several versions of
related passages limit their independence.

These comparisons separate two questions. Repeating the operation matters even
if one uses the original prior words throughout. Allowing the new words to
affect the next decision adds much less. The first inferred alignment in
training helped, with little further improvement on the second pass. Even the
direction of the effect of realigning the supplied opening can change with the
score being used.

## Length and stopping

| What must match                             | Successes for Strong |  Eligible |   Rate |
| ------------------------------------------- | -------------------: | --------: | -----: |
| Next position including End                 |            1,976,367 | 3,727,525 | 53.02% |
| Next lexical token when one follows         |            1,573,136 | 3,069,905 | 51.24% |
| Next lexical token absent from visible text |              133,806 |   880,932 | 15.19% |
| Next two real positions                     |            1,261,875 | 3,458,725 | 36.48% |
| Next three real positions                   |              904,470 | 3,324,325 | 27.21% |
| Next six real positions                     |              373,453 | 2,921,445 | 12.78% |
| Next six after exactly six given            |               15,817 |   129,905 | 12.18% |
| Entire ending after exactly six given       |                2,661 |   129,905 |  2.05% |

Of 134,400 requests after the last real position, Strong stopped immediately
127,999 times (95.24%). Of the 270,307 immediate stops, only 47.35% were
correct. A successful ending includes End at the right place. On the common
six-position opening, Limited recovered 14,166 next sixes and 2,176 complete
endings. Strong gained on the former in every direction and on the latter in 29
of 30. Reading the original prior words after the first decision recovered
15,692 next sixes and **2,683** whole endings, slightly ahead of Strong on the
longer task.

Removing punctuation before training and writing gives 327,351 exact sixes in
2,395,910 opportunities (13.66%), against Limited's 296,203 (12.36%). Strong
wins 36,775 and loses 5,627, gaining in all 30 directions. These are different
targets with different opening boundaries.

## How much is possible by copying?

For the next six positions count a new word when its spelling occurs neither in
the **whole** source nor the supplied target beginning. A lexical token begins
with a letter or number. Different inflections count. The conditions in this
table use the true answer after writing.

| Restriction                                                                     |  Eligible |   Align | Paired words | Limited |  Strong | Single witness allowed |
| ------------------------------------------------------------------------------- | --------: | ------: | -----------: | ------: | ------: | ---------------------: |
| At most half of all reference lexical occurrences have a spelling in the source |   375,409 |     654 |        2,271 |   3,105 |   6,377 |                  6,671 |
| Clear of prior overlap                                                          | 2,219,215 | 168,993 |      210,226 | 227,774 | 252,507 |                220,750 |
| Needs a new lexical Mass                                                        | 2,163,349 |       0 |       48,553 |  72,441 | 110,515 |                111,230 |
| Needs two distinct new lexical Masses                                           | 1,292,484 |       0 |        5,256 |   9,098 |  31,839 |                 35,117 |
| Six positions absent from earlier training and visible input                    | 2,462,367 |       0 |       62,725 |  96,871 | 127,446 |                122,884 |
| Hard                                                                            |   987,431 |       0 |        3,547 |   4,741 |  15,680 |                 16,563 |

**Clear** excludes an entire verse if any version shares eight consecutive
alphabetic words, ignoring punctuation and other tokens, with any training or
development text. Shorter texts must avoid a full match. **Hard** requires
clear, two distinct new lexical Masses and the six-position absence check across
all six training editions and both parts of the input. On Hard, Strong beat
Limited in 30 directions and the literal-anchor Seed in 30. The single-witness
variant did better than Strong in 24.

Strong reached six real positions on 2,637,417 of the 2,921,445 openings. It
actually **proposed** two or more new lexical spellings in 390,957 sixes. Of
these, 276,417 also passed both absence and clear screens. Of the latter, 15,680
were exactly right (5.67%). Limited was right 6,652 times on this same selected
set. An easier answer might be right if Strong unnecessarily changed something.
Distinguish this rate from 15,680/987,431 (1.59%) when the target requires all
three conditions.

### The editions matter

| Source to target | Eligible |  Align | Paired words | Limited | Strong |
| ---------------- | -------: | -----: | -----------: | ------: | -----: |
| asv to web       |   95,808 | 23,775 |       35,069 |  36,330 | 41,669 |
| web to asv       |   97,437 | 23,714 |       27,830 |  32,411 | 35,920 |
| asv to dby       |   95,611 | 30,099 |       32,636 |  32,270 | 32,641 |
| asv to bsb       |   88,830 |  3,166 |        4,946 |   5,430 |  6,673 |
| bsb to asv       |   97,437 |  3,095 |        3,782 |   4,970 |  6,003 |
| bbe to ylt       |  102,167 |  1,413 |        2,066 |   2,590 |  3,614 |
| ylt to bbe       |  104,436 |  1,436 |        2,539 |   3,028 |  4,661 |

On the closely related asv to dby comparison, Strong beats paired words by just
five. On bbe to ylt it more than doubles the number of exact sixes over Align,
yet recovers only eight complete endings against Align's thirteen. See
[all directions](results/test.tsv) and the
[repeat without punctuation](results/test.words.tsv).

## Whole passages from Start

Here the writer receives no target opening. It can only learn the requested
wording from earlier training pairs. Exactness requires the entire utterance
through End.

| Writer                    | Initial six |  Entire | Entire and changed | Entire with a new word | Entire with two new words |
| ------------------------- | ----------: | ------: | -----------------: | ---------------------: | ------------------------: |
| Eligible                  |     134,250 | 134,400 |            133,308 |                130,814 |                   124,536 |
| Copy                      |      10,608 |   1,092 |                  0 |                      0 |                         0 |
| Paired words              |      13,809 |   1,215 |                395 |                    334 |                        81 |
| Limited                   |      16,659 |   1,084 |                432 |                    289 |                        38 |
| Seed                      |      20,240 |   1,620 |                912 |                    750 |                       390 |
| Strong                    |      20,714 |   1,603 |                951 |                    788 |                       419 |
| Read original prior words |      20,548 |   1,600 |                948 |                    778 |                       399 |
| Single witness allowed    |      18,431 |   1,199 |                757 |                    616 |                       337 |

Columns requiring a new word count distinct lexical spellings absent from the
source. Strong actually attempted at least two in 90,604 passages, yet its 419
exact successes represent just 0.34% of passages requiring them. It lost some of
the passages that would have been right by copying. Total exact went down from
Seed even though more genuine changes succeeded. See
[the Start scores](results/test.start.tsv).

## What does giving six words of help do?

Here the opening is six positions, which may include punctuation. Compare only
the rest, grading from position seven in the reference and position seven in
each proposed utterance. On the 129,905 common requests Strong completed the
whole remainder correctly 1,754 times when it generated its own start, and 2,661
when given the true opening.

[Additional descriptive counts](endings.py) on these same responses show 1,005
successes with the opening alone and 98 with the self-generated beginning alone.
For the latter, generating a different beginning can leave the writer on the
right source word for later positions.

| Exact through End with the true opening         | Eligible | Align | Paired words | Limited | Strong |
| ----------------------------------------------- | -------: | ----: | -----------: | ------: | -----: |
| At least six positions remain                   |  129,905 | 1,794 |        2,221 |   2,176 |  2,661 |
| Needs a new word                                |  122,882 |     0 |          531 |     540 |    998 |
| Needs two distinct new words                    |  111,374 |     0 |           77 |      60 |    377 |
| At least twelve positions remain                |  106,500 |   636 |          927 |     860 |  1,170 |
| At least twelve remain and two new words needed |   96,503 |     0 |           46 |      28 |    246 |
| The preceding row, also clear                   |   76,257 |     0 |           33 |      23 |    160 |

The [additional table](results/test.endings.tsv) uses the whole source and the
supplied beginning when deciding what counts as new. It was computed after the
main comparisons.
