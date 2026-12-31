# What changed the next position?

[Experiment](README.md) · [Plan](plan.md) · [Reproduction](reproduce.md)

The report below uses 2022 exchanges. In [development](results/dev/paired.tsv)
Full had gained 4,963 positions over Local in 575,170 prompts, 4,201 from the
common-opening subset. Add had beaten the displaced-question version by 107 on
90,492 uncommon new words and 26 overall. On evaluation those differences shrank
to 44 on uncommon new words and **−13** overall.

Each comparison holds the human prefix fixed and scores the next recorded
position. Different completions can both be reasonable. Overlapping prefixes and
repeated speakers, subjects and debates make observations dependent. Treat the
counts as descriptive.

## Question order and role

| [Comparison](results/test/paired.tsv) | Left correct | Right correct | Left alone correct | Right alone correct |
| ------------------------------------- | -----------: | ------------: | -----------------: | ------------------: |
| Full vs Local                         |      151,230 |       148,893 |              5,288 |               2,951 |
| Full vs Copy                          |      151,230 |       147,122 |             10,056 |               5,948 |
| Full vs wrong question                |      151,230 |       149,904 |              4,322 |               2,996 |
| Full vs reversed question             |      151,230 |       149,520 |              4,223 |               2,513 |
| Full vs displaced training questions  |      151,230 |       150,489 |              2,767 |               2,026 |
| Front vs Local                        |      150,511 |       148,893 |              4,109 |               2,491 |
| Echo vs Local                         |      149,576 |       148,893 |              1,085 |                 402 |
| Add vs Local                          |      148,920 |       148,893 |                124 |                  97 |
| Full vs Front and Echo without Add    |      151,230 |       151,188 |                101 |                  59 |
| Other turns vs Local                  |      144,289 |       148,893 |             24,625 |              29,229 |

All rows have 454,943 prompts. Copy continues a repeated sequence of at least
two positions inside the question. Other takes the most frequent filler at the
same position in speeches outside these earlier exchanges, falling back to
Local. Other has **more** text. The smaller, role-specific body of replies gives
better continuations here.

Wrong swaps the preceding question cyclically within a chamber, grouping by
debate and respondent. This can retain clues to the subject. In 347,700 prefixes
the control retains both the debate and respondent. Full still leads 115,636 to
114,803 there. Displacing earlier questions instead preserves the entire ordered
set of earlier replies. Local's six-position outputs agree exactly under this
change. The count of retained cross-turn links falls from 17,642 to 6,376.

Reversing a new question except for `?` leaves the set of cues unchanged. Only
Front reads their order in the short Full procedure. After six visible positions
Full and its reversed variant give **identical next choices**. Any claim about
understanding the order of a request would outrun this test.

## Conventional openings

A formula is a recorded opening triple used in at least 1% of earlier replies.
Examples include `my hon .` (9,442 times), `my lords ,` (8,697) and `the hon .`
(7,414). This definition sees the recorded text for retrospective counting only.
k is the number of visible reply positions.

| Subset                | Prompts |    Full |   Local | Difference |
| --------------------- | ------: | ------: | ------: | ---------: |
| k below 6, formula    |  27,317 |  17,110 |  15,232 |     +1,878 |
| k below 6, other      |  60,666 |  23,718 |  23,923 |       −205 |
| k at least 6          | 366,960 | 110,402 | 109,738 |       +664 |
| k at least 16         | 222,599 |  61,602 |  61,226 |       +376 |
| Stop as next position |   1,210 |     469 |     468 |         +1 |

Only the first three rows partition the data. With no visible opening, Full
finds 5,327 first positions to Local's 5,331. With one position supplied it
finds 6,727 to 5,482. From the question alone Full matches 158 of 14,575
six-position spoken openings, only 14 distinct strings. Local matches 75, all
one string. [Run counts](results/test/six.tsv)

The Lords account for 1,755 of the full net gain in 118,559 prompts and the
Commons for 582 in 336,384. The full comparison favors Full on 98 dates and
Local on three. Its best single date contributes 68 net hits and best
respondent 381. Under the stricter exclusions below, after six visible positions
Full gains 633 in 340,947 prompts and the largest individual contribution falls
to 43.

## When the recorded next word is new

Call the position **rare** if its Mass is alphabetic, absent from both the
actual question and earlier reply, and present in fewer than 1% of old replies
through position 48. This excludes successes by copying the question. It also
selects a domain where a rule designed to introduce uncommon words has a
built-in advantage. The writer has no advance knowledge of this mask.

| Rare positions                                   | Prompts | Local |   Add | Wrong Add | Shifted training Add | Transposed Add |
| ------------------------------------------------ | ------: | ----: | ----: | --------: | -------------------: | -------------: |
| All                                              |  71,617 | 5,965 | 6,063 |     6,019 |                5,997 |          6,033 |
| Displaced question matches debate and respondent |  54,301 | 4,524 | 4,601 |     4,571 |                4,549 |          4,575 |
| Clean                                            |  59,950 | 4,820 | 4,905 |     4,870 |                4,852 |          4,885 |
| Clean and new speaker pair                       |  35,004 | 2,840 | 2,890 |     2,872 |                2,864 |          2,875 |

**Clean** requires k at least six, first occurrence of the folded question,
neither turn by a chair, no whole-turn repeat or 32-position run from earlier
speech in either turn, and a target outside a conservative list of surname
components. Names derive only from release metadata for scoring. Ordinary words
can be names and the list cannot catch every person. A new speaker pair was
absent as an ordered pair from the earlier selected exchanges.

Transposing reverses the recorded relation and keeps its evidence. The natural
direction does best here. Even Wrong Add gains 54 over Local. On the 402 rare
positions where Add and Wrong Add differ, Add alone wins 96, Wrong Add 52. When
the debate and respondent also match the tally is 75 to 45. Across all positions
with this match Add trails Wrong Add by eight.

Combining methods has costs. On rare targets Echo displaces 87 correct answers
and can gain none. Full gets 5,988 to Wrong Full's 6,071. Requiring both checks
for repeated and different words gives Corroborated 6,055 to Wrong
Corroborated's 6,064. It recovers 67 rare positions from Full but loses 269
overall. An improvement on all prompts does not imply that the actual question
helped with words outside it.

### Withholding respondents

For a fixed roughly one-quarter hash sample of speaker IDs, discard **all**
earlier pairs involving any designated speaker and all other turns by one. Match
the remaining counts in a second run by selecting on hashed turn IDs instead,
retaining chronology. Each uses 78,216 pairs and 197,653 other turns. They
differ in text, so this sensitivity check cannot isolate the effect of familiar
speakers.

| Earlier evidence           | Full / 128,278 | Local / 128,278 | Add on rare / 19,828 | Local on rare / 19,828 |
| -------------------------- | -------------: | --------------: | -------------------: | ---------------------: |
| All                        |         42,764 |          41,957 |                1,624 |                  1,607 |
| Designated speakers absent |         41,524 |          40,793 |                1,452 |                  1,432 |
| Matched counts             |         41,861 |          41,103 |                1,481 |                  1,473 |

All rows use the same evaluation prompts with a designated respondent. Removing
familiar speakers leaves most of Full's **relative** gain. On the 16,589
naturally unseen respondent prompts using all earlier evidence, Full gets 5,195,
Local 4,986, and one person contributes 109 net hits. Add gets only 4,989.

## Does one alignment license another?

[The activation table](results/test/activations.tsv) conditions on changes from
Local. Its rows overlap. For Add, requiring the cue and proposal also to be
outside the name list, as well as the clean conditions above, leaves 635
changes. Excluding words sharing the first four characters or within two edits
leaves 540. There Add makes 81 corrections against 68 losses.

Of all 734 changes, 417 combine a directed link with a position that **no single
earlier link witness** supplied. These changes win 69 times and lose 50. The
remaining 317 with a joint witness win 55 and lose 47. In 691 changes at least
six reply positions are visible. Their last six together with the proposal form
a string absent from all old speech in 633 cases, with 97 wins and 82 losses.
The separate pieces of these new combinations can be very familiar.

We tried three more aggressive rules on just the next position. A shared slot
means x and y have each been observed with the same immediate left and right
neighbors. D counts placement in earlier replies, E in other turns.

| Rule against Local                                           | Changes | Wins | Losses |
| ------------------------------------------------------------ | ------: | ---: | -----: |
| Add                                                          |     734 |  124 |     97 |
| Raw, omit quarter checks                                     |  60,934 |  530 | 14,124 |
| Switch, shared slot and D(x), no D(y), E(y) well supported   |     107 |   10 |     29 |
| Untested, shared slot and strong D(x), neither D(y) nor E(y) |   8,494 |    6 |  2,690 |

Even Raw gets 6,245 rare targets. The accompanying losses on other words make
this unusable without a reliable way to tell when a change is called for. Shared
placement somewhere else proved a particularly weak guide to using an otherwise
unwitnessed position here.

An incidental link can even yield the right word. In a question on rail fares,
`slough` occurs in well wishes to a colleague. Five earlier exchanges connect
that Mass to `seriously`, which happens to complete `very , very` correctly,
overriding `good`. In another example, `deals` → `agreements` has 50 earlier
witnesses across 43 dates. It correctly continues `as part of the free trade`
but changes a correct `deals` after `it is important to have trade`. Agreement
with one transcript alone establishes little about Meaning.

### Continuing after a change

After grading, we [replayed the saved paths](results/test/changes.tsv) on
prompts where the very first choice differed from Local. Each side continues its
own choices. Changes gives the starting population. At each later step count
only cases where the reference reaches that position including End.

| Procedure | Changes | Exact one, procedure / Local |   Exact two | Exact three | Exact six |
| --------- | ------: | ---------------------------: | ----------: | ----------: | --------: |
| Front     |  11,287 |                4,109 / 2,491 | 3,001 / 870 | 1,974 / 458 |  214 / 83 |
| Echo      |   4,291 |                  1,085 / 402 |   355 / 155 |     95 / 50 |     5 / 3 |
| Add       |     734 |                     124 / 97 |     40 / 24 |      11 / 6 |     0 / 3 |

When Add changes the first position, none of 728 available four-position runs
match throughout. A good first word can still leave several reasonable paths,
especially after the routine opening.

Example IDs for [replay](reproduce.md) are `ParlaMint-GB_2022-02-03-commons.u7`
at k = 18, `ParlaMint-GB_2022-03-03-commons.u107` at k = 6 and
`ParlaMint-GB_2022-03-14-lords.u90` at k = 9. All use
[ParlaMint-GB 5.0 with the attribution and modifications here](README.md#sources).
Contains Parliamentary information licensed under the
[Open Parliament Licence v3.0](https://www.parliament.uk/site-information/copyright-parliament/open-parliament-licence/).
