# What prompted the additional checks?

These are development observations. The [plan](plan.md) and
[original rules](direct.md) preceded them. The later experiments ask questions
suggested by their successes and failures. The [reproduction guide](guide.md)
explains exactly how to reconstruct the observations and every rule. Each result
concerns a **whole opening**, truncated at 96 original positions.

## A substantial inventory of unlabelled pairs

In training, the two independently ordered piles each contained **171,811**
openings. The program found 144,859 of the Simple openings' ordinary
counterparts with its first [visible vote](results/train.direct.tsv). Requiring
unique choices in both directions retained 131,769 pairs, 128,958 of them
correct. Further requiring two qualifying origins left 124,772 pairs, 121,988
correct. The [exchange experiment](worked.md) used all these last pairs without
their scores against the known items.

The two-origin condition does not guarantee higher accuracy. The 6,997 visible
reciprocal choices it omitted were **6,970 correct**. In calibration the
corresponding 402 were all right, as were the 77 in development. Every one of
those calibration and development pairs shared a spelling in the first four
positions. A single distinctive origin can suffice for a name. These matches may
also share many common words and have matching order. In the hidden experiment
the single-origin reciprocal winners were only 95 of 163 correct in calibration.
They were 28 of 36 in development.

Among the 154,231 equal-title training subjects the initial two-origin export
gave the writer 112,172 candidate pairs, 110,071 correct. A later
[sequence of reciprocal proposals](sequence.md) increased the exported count to
142,227, of which 139,400 were right. These exports keep both endpoints within
that cohort after decisions have been made on the whole mixed inventory.

## New articles among training alternatives

Calibration has 9,833 questions per direction and 181,644 alternatives.
Development has 2,016 and 173,827 respectively. Each includes equal and
different titles, and every actual answer is among the supplied paragraphs. For
this table the columns count Simple questions answered correctly, with the
number of questions as denominator. The **hidden** projection retains only
lowercase words composed entirely of letters. It drops the first four positions
and any later use of their spellings. A position can be invisible and still
contribute to the distance between other positions.

| Rule                                                | Calibration visible | Calibration hidden | Development visible | Development hidden |
| --------------------------------------------------- | ------------------: | -----------------: | ------------------: | -----------------: |
| First agreeing positions from Start                 |               7,486 |                  0 |               1,544 |                  0 |
| Shared capitalized spellings                        |               6,877 |                  0 |               1,446 |                  0 |
| Shared numerical spellings                          |               3,141 |                  0 |                 708 |                  0 |
| Shared distinct spellings                           |               7,295 |              2,224 |               1,522 |                495 |
| Distinctive single words                            |               7,311 |              1,336 |               1,529 |                299 |
| Distinctive adjacent pairs                          |               7,364 |              2,207 |               1,528 |                489 |
| Distinctive origin count then shared spelling count |               8,208 |              2,421 |               1,695 |                545 |
| Count, rarity and shared spellings                  |               8,262 |              2,333 |               1,703 |                520 |
| Also compare reflected displacements                |               8,172 |              2,181 |               1,686 |                482 |
| Also compare actual displacements                   |               8,290 |              2,390 |               1,709 |                532 |

The original [calibration](results/calibrate.direct.tsv) and
[development](results/dev.direct.tsv) tables include the other variants, reverse
direction and paired gains and losses. The last row in reverse gave 7,818 and
2,185 correct in calibration and 1,626 and 499 in development, visible and
hidden. Numbers and capitals are unavailable in the hidden rows by design.

Adding the displacement comparison to the vote already using origin counts,
rarity and shared words changed 259 visible calibration decisions. Of those 66
became right and 38 became wrong. On hidden calibration it changed 1,183
decisions, with 95 gains and 38 losses. Most changes in each case left two
different wrong answers.

Every rule here inherits a useful preliminary restriction. The known answer must
share at least one qualifying singleton or adjacent pair. The restriction
admitted 9,627 calibration answers when visible and 3,865 when hidden, and 1,975
and 839 in development. Removing it motivated the
[unrestricted comparison](unrestricted.md). Adding over five million
alternatives led to [a separate study](open/pilot.md).

## The original words and their order

Both title cohorts include long shared passages. Excluding exact first-four
spelling overlap, shared stretches of six positions and whole openings already
present in training left 270 calibration questions and 55 development questions.
Simple→ordinary gave 124 and 19 correct in the visible condition, 25 and 4 in
the hidden condition. Requiring in addition that every shared lexical spelling
have only unmarked lowercase uses left just 20 and 7. Neither projection found a
correct answer on those small subsets.

To hold the shared spellings fixed, the [placement comparison](positions.md)
requires a genuine alternative with exactly the same set of words shared with
the question, as well as matched prefix length, numbers and capital counts.
Cases are consequently scarce. At least two shared words are required and one
must be a qualifying singleton. Each tied winner gets an equal share of one
point.

| Sample              | Questions | Rivals | Completely tied | Displacement | Reflection | Same order |
| ------------------- | --------: | -----: | --------------: | -----------: | ---------: | ---------: |
| Calibration visible |        33 |    132 |           12.30 |        12.82 |      12.51 |      15.92 |
| Calibration hidden  |       115 |    752 |           34.71 |        55.50 |      29.78 |      55.75 |
| Development visible |         4 |      7 |            1.58 |         2.17 |       0.75 |       2.33 |
| Development hidden  |        27 |    128 |            8.21 |         9.90 |       7.66 |       9.96 |

The completely tied score gives each alternative the same credit. The main
visible comparison gave little evidence of a displacement effect. The hidden
cases suggested a benefit from order. Many retained words can agree because a
writer copied an entire phrase. In the hidden calibration cases without even a
single shared six-position stretch, only 45 comparisons remained. The
displacement score was 16.85 against 13.57 for reflection and 14.13 for a
complete tie.

## Nominal rivals can be easy for the wrong reason

In [these two-way comparisons](rivals.md) the ordinary English article with the
identical title points to a different item. The calibration sample has 198
Simple questions. The visible rule chose the actual counterpart 176 times, the
rival 19 times, and tied 3 times. But 143 rivals had a separate ordinary
disambiguation mark. **Choosing the longer paragraph alone got all 143 right.**
On development, 34 of 41 rivals bore that mark.

After requiring the ordinary rival explicitly unmarked, no Simple mark and no
phrase suggesting a list of senses on any side, just 44 and 6 questions
remained. On those, the visible vote gave 32 and 4 correct. Forcing the
[balanced word quota](rival_length.md) and counting ordered endpoints up to four
positions apart gave 39 and 4, with one tie in development. Limit calibration
further to openings favoring the wrong subject and no shared stretch of six with
the right one. Nine remain. The main rule found one. A matching topic can
genuinely be hard to distinguish from a namesake.

## Changing an earlier answer

After the first [learned exchanges](exchange.md), replacing Simple words
globally did substantial damage. This table gives the number of Simple questions
newly right and previously right but now wrong.

| Intervention                  | Calibration visible | Calibration hidden | Development visible | Development hidden |
| ----------------------------- | ------------------: | -----------------: | ------------------: | -----------------: |
| Replace, learned partners     |         +151 / −643 |         +99 / −531 |          +38 / −114 |         +20 / −124 |
| Replace, rotated partners     |         +134 / −594 |         +92 / −452 |          +31 / −108 |         +26 / −109 |
| Add a signed agreement        |          +63 / −223 |         +32 / −181 |           +17 / −40 |           +8 / −53 |
| Add one with rotated partners |            +1 / −24 |           +3 / −19 |             +0 / −3 |            +0 / −8 |
| Allow new candidates as well  |          +64 / −235 |         +39 / −200 |           +19 / −44 |          +10 / −61 |

The [additive comparison](addition.md) kept every literal alignment. Seven
hidden calibration gains and two hidden development gains came from answers
excluded by the original proposal rule when new candidates were allowed. A
different decision about **when** to use this evidence helped. Changing a
visible choice only if it lacked unique reverse confirmation and the new answer
had it gave +40 / −1 on calibration and +10 / −0 on development for signed
addition.

[Requiring both endpoints free](reciprocal.md) left +38 / −0 for that visible
calibration comparison. But the same condition with a fresh literal vote using
only Start gave **+539 / −1**. This much stronger control prompted the
[sequence](sequence.md). Its improvement can come from complementary literal
evidence. Giving sole credit to learned exchanges would overstate their effect.

## Evidence without shared words

Removing all words except a [disjoint inventory](disjoint.md) of 493 ordinary
and 493 Simple spellings was severe. Requiring two corresponding indices at one
signed distance to propose a pair admitted just three of 9,833 true visible
calibration cases. None was selected. It admitted no correct counterpart among
the 2,016 visible development cases.

We then [counted all contributions](coincidence.md), including common words and
common pairs of words. This asks a narrower question about aggregate evidence.
Compare every query to all other articles in its cohort with matching numbers of
projected words on both sides. Remove questions in single-member groups from
both counts. The table shows the number of agreements on real pairs and the
expected number on unrelated alternatives, giving each query equal weight.

| Correspondence evidence                       | Calibration actual | Calibration expectation | Development actual | Development expectation |
| --------------------------------------------- | -----------------: | ----------------------: | -----------------: | ----------------------: |
| First table, one word                         |              8,608 |                6,961.34 |              1,723 |                1,398.03 |
| Rotated partners, one word                    |              6,762 |                6,569.88 |              1,280 |                1,223.26 |
| First table, two words at equal displacement  |                 11 |                    4.19 |                  0 |                    0.48 |
| Second table, two words at equal displacement |                 30 |                    3.38 |                  7 |                    1.44 |

The first table has 9,776 and 1,934 eligible pairs. The second has 9,779 and
1,951. One pair can contribute several observations. In the
[breakdown](contributors.md), `film` ↔ `movie` contributes 388.40 of the
calibration excess for single words, and `population` ↔ `states` contributes
312.26. The [worked examples](worked.md) explain how the latter relationship
arises. Of the second table's 30 signed agreements, 14 come from
`legislative assembly` ↔ `electoral district`. That single phrase also
contributes six of the seven in development. These are strong reasons to check
for the influence of repeated conventions before drawing a conclusion about the
Meanings of individual words.

## Letting several perspectives settle the same roster

A [sequence](sequence.md) starts with the original confirmed pairs and lets
other literal votes accept further pairs only if both endpoints remain free.
Here and below, **with fallback** means that a query with no accepted match
keeps its original choice. That last choice can duplicate an earlier assignment
and cannot be used as a one-to-one pairing.

| Simple questions    | Confirmed and right | Confirmed | With fallback | Gain over first answer | Loss |
| ------------------- | ------------------: | --------: | ------------: | ---------------------: | ---: |
| Calibration visible |               8,807 |     9,046 |         9,024 |                    741 |    7 |
| Development visible |               1,801 |     1,852 |         1,848 |                    142 |    3 |
| Calibration hidden  |               2,380 |     3,600 |         2,601 |                    233 |   22 |
| Development hidden  |                 551 |       790 |           583 |                     55 |    4 |

Putting Start first gave 9,098 and 1,873 correct with fallback on the visible
piles. Reversing the order of the extra perspectives while keeping the first
choice fixed gave 8,921 and 1,826. An observation's usefulness depends on which
earlier agreements have already claimed the page.

After the main sequence, adding signed observations from the learned
correspondences found 14 correct out of 15 extra reciprocal assignments in
visible calibration and 4 out of 6 in development. With original choices as
fallback the gains were 10 and 3 with no losses. In hidden calibration only **6
of 88** extra reciprocal assignments were right and **none of 15** in
development. An incorrect assignment can leave the fallback score unchanged if
that earlier choice was wrong too. The count of additional correct pairs and the
count of additional errors matter separately.

## Removing the earlier assignments

When two pages choose one another uniquely, what if we take them both out and
repeat the [original search](remainder.md)? The table shows Simple questions
answered correctly with fallback after three rounds.

| Sample              | First search | Same incidence counts | Recount after removal | Changing perspective without removal |
| ------------------- | -----------: | --------------------: | --------------------: | -----------------------------------: |
| Calibration visible |        8,290 |                 8,726 |                 8,851 |                                9,024 |
| Development visible |        1,709 |                 1,785 |                 1,813 |                                1,848 |
| Calibration hidden  |        2,390 |                 2,445 |                 2,517 |                                2,601 |
| Development hidden  |          532 |                   542 |                   557 |                                  583 |

Making a new count admitted a few correct answers the original procedure could
never select. Of the 1,281 correct confirmations made in rounds two and three in
visible calibration, just 19 used an answer the original search never proposed.
The main effect of removal was to alter the competition between already
available answers.

A previous erroneous assignment can make success impossible. In visible
calibration 145 of 2,319 open questions in the second round had lost the page
they needed. In the third round of the recount this was 233 of 1,138.
Nevertheless 34 and 46 of those questions, respectively, acquired new unique
reciprocal assignments, all wrong. In hidden calibration only 82 of 486 new
confirmations in the third round of the recount were right. Of the remaining
404, 140 had lost the right page before that round began.

## Allowing the most common spellings to take part

Every visible ordinary page sharing even one word now qualifies. Removing the
[frequency limit](unrestricted.md) affects both the proposed alternatives and
the scores of those admitted earlier. The shared spelling count tests the first
of these effects alone. It always counts every shared distinct word, including
frequent ones.

| Sample              | Shared spelling count, earlier | Same count, all | Main vote, earlier | Main vote, all | Newly right with main vote | Newly wrong |
| ------------------- | -----------------------------: | --------------: | -----------------: | -------------: | -------------------------: | ----------: |
| Calibration visible |                          7,295 |           6,398 |              8,290 |          6,892 |                        346 |       1,744 |
| Development visible |                          1,522 |           1,365 |              1,709 |          1,457 |                         73 |         325 |
| Calibration hidden  |                          2,224 |           2,089 |              2,390 |          2,605 |                        595 |         380 |
| Development hidden  |                            495 |             442 |                532 |            564 |                        113 |          81 |

In visible calibration this let 9,816 correct answers into consideration, up
from 9,627 earlier. Just 19 of the 346 main-vote gains used a previously
excluded answer. With names and opening words hidden, admission rose from 3,865
to 9,655. This time 269 of 595 gains used those opportunities. The same change
of rule can be costly when the available evidence is distinctive and useful when
it is scarce.

The [calibration and development tables](results/README.md) keep the effects on
every specified vote and the counts from both title cohorts separate.
