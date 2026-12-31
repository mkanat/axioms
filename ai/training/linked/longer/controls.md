# Which part helped?

The [main results](README.md) show what can be supplied after one visible change
and how two further words alter the answer. [Methods](methods.md) specifies the
competing rules. These counts come from the same frozen test prompts throughout.
“New” requires a word absent from the whole prompt in **every** reference
ending.

## Observations and ranking

| Exact entire ending                              |    Direct | Two or more languages | One language | One language, new |
| ------------------------------------------------ | --------: | --------------------: | -----------: | ----------------: |
| Questions                                        |     2,863 |                   694 |        5,866 |             3,287 |
| Copy from the same cut                           |       222 |                   229 |        1,375 |                 0 |
| Copy after literal realignment                   |     1,301 |                   266 |        1,564 |                 0 |
| Earlier rule                                     |     2,605 |                   371 |        2,210 |               350 |
| Short changes, larger table                      |     2,602 |                   384 |        2,285 |               397 |
| **Wide changes, larger table**                   | **2,604** |               **385** |    **2,284** |           **403** |
| Require at least two frames                      |     2,603 |                   383 |        2,277 |               383 |
| Require three narrower frames                    |     2,608 |                   375 |        2,230 |               353 |
| Require unique reverse winner                    |     2,603 |                   382 |        2,263 |               399 |
| Prioritize coverage                              |     2,522 |                   333 |        2,008 |               394 |
| Prioritize spelling                              |     2,570 |                   365 |        2,199 |               416 |
| Disregard earlier choice when any new offer fits |       578 |                   327 |        1,930 |               325 |

On the one-language questions, replacing the earlier rule with the wide rule
gained 116 answers and lost 42. Much of this came from the changed observations
and priorities. Limiting the same table to three-word forms recovered one more
ending overall. For one-language cases requiring a new Mass, spelling was
useful. These comparisons use only the learned pairs, even in the spelling row.

**The priority also changed what the writer attempted.** On the 751 one-language
examples requiring three new positions, putting coverage first recovered 15,
against six for shared count first. Across the full one-language panel coverage
first **supplied** at least three new positions 641 times, of which 16 matched a
reference, compared with 262 attempts and six matches for the main rule. It
sometimes found a rare, specific exchange. More often a rare exchange gave it a
long way to be wrong. One such exact answer matched one of several references
where a shorter answer would also have been accepted.

## Concentration and recapture

The [text audit](audit.py) compares whole rows after case folding. Remove a
question if **any** of its source or reference rows equals a training row
outside a single gap of zero to two consecutive tokens on each side. This
removes many short rows. Of the 18,818 distinct texts, 12,535 had a neighbor
under this rule. The rows below each select from the questions requiring a new
word, without combining restrictions.

| Wide rule, new only                |  Direct | Two or more |       One |
| ---------------------------------- | ------: | ----------: | --------: |
| All                                | 224/319 |      62/264 | 403/3,287 |
| No near row                        |   47/88 |       13/93 |  51/1,050 |
| No source or reference owned by CK |  74/113 |      31/151 | 195/1,929 |
| No apostrophe anywhere             |  74/129 |      33/170 | 195/1,871 |
| Distinct changes                   |     149 |         253 |     3,160 |
| Each change weighted equally       |   44.2% |       21.3% |      9.4% |

Classify a change by matching the source to the lowest-ID reference, trimming
the longest equal prefix and then the longest remaining equal suffix. Each
distinct ordered pair of remainders gets the same total weight in the last row.
Remove CK from evaluation only. This leaves all the training evidence intact.

On those 1,050 one-language questions with a new word required and no near
training row, the earlier, short and wide rules got 46, 52 and 51 correct. When
all 5,866 one-language questions were considered, 95 wide outputs equaled a
training row, including two of the 262 outputs supplying three or more new
positions. No such copy earned exact credit.

## How much of the extra clue was simply copying?

For the matched questions with one clear target and two more supplied words,
score the suffix **after** those two positions. Even the simple copying rule can
use the extra overlap to find a better cut.

| Same suffix                        | Questions | Shift, withheld | Shift, supplied | Earlier, supplied | Short, supplied | Wide, supplied |
| ---------------------------------- | --------: | --------------: | --------------: | ----------------: | --------------: | -------------: |
| Direct                             |     2,168 |           1,020 |           2,095 |             2,104 |           2,099 |          2,095 |
| Two or more                        |       251 |              95 |             154 |               162 |             167 |            167 |
| One                                |     3,811 |           1,172 |           1,793 |             1,882 |           1,890 |          1,923 |
| One, three new originally required |       705 |               0 |               0 |                 5 |               5 |             28 |

On that last restriction there were only seven comparable direct and 16
two-or-more-language questions. The wide procedure recovered two and one
respectively both with and without the extra clue. Direct and two-or-more
results therefore give little evidence about gains on long new continuations. On
the full one-language matched set, 1,245 whole early guesses were right, 1,543
were right with the first two positions ignored and 1,923 were right when
supplied those positions.

## Common origins

The [intermediate-form comparison](book.py) tries `X` to `Z` to `Y` when each
step has at least two shared frames. It prefers the largest smaller coverage on
the two steps. An offer can be indirect even when `X` and `Y` also shared a
frame. The stricter row removes such offers altogether. An empty proposal gets
zero credit.

| Exact entire ending                                              | Direct | Two or more |   One |
| ---------------------------------------------------------------- | -----: | ----------: | ----: |
| Questions                                                        |  2,863 |         694 | 5,866 |
| Any common origin                                                |    274 |         170 | 1,307 |
| Matched scrambled origin                                         |    146 |         106 |   784 |
| No direct offer                                                  |      1 |           4 |    38 |
| No direct offer, scrambled                                       |      0 |           0 |    15 |
| Earlier rule alone                                               |  2,605 |         371 | 2,210 |
| Try changes without direct support where the earlier rule copies |  2,587 |         363 | 2,171 |
| Same fallback, scrambled                                         |  2,587 |         363 | 2,173 |

Of the 38 one-language successes without a direct offer, 12 required a new Mass.
Against the scrambled control, restricting to questions with proposals on both
sides gives smaller differences. The same trial can appear in all of the
following rows. They measure sensitivity to the control.

| One language, no direct offer | Both proposed | Common only correct | Scrambled only correct | Both correct |
| ----------------------------- | ------------: | ------------------: | ---------------------: | -----------: |
| Original                      |         4,471 |                   9 |                      3 |           12 |
| Shuffle 1                     |         4,467 |                  12 |                      2 |            9 |
| Shuffle 2                     |         4,469 |                   8 |                      3 |           12 |
| Shuffle 3                     |         4,470 |                  12 |                      2 |           10 |
| Shuffle 4                     |         4,454 |                  12 |                      2 |            9 |

**Exploratory check after scoring.** A direct shared frame might have been
excluded because it was crowded or too short. We [searched again](absence.py)
without either restriction, testing whether replacing one form by the other in
**any** training text produced another complete training text. Among the 4,800
one-language proposals surviving the original restriction, 2,892 survived this
stronger check. Sixteen were exact and six of those required a new word. For the
original scramble the corresponding results were 3,415 of 4,565 proposals, eight
exact and one requiring a new word among the exact answers. All four successes
on two-or-more-language questions and the one direct success survived this
check.

## Blind readings and what a hit means

[The planned readings](review.py) used 50 pairs of utterances per condition.
Both readers had to judge the candidate natural and an ordinary restatement of
the same assertion, question or instruction, including participants, time,
quantity and polarity. Each side had its own readers and a different order.
Across 200 readings per side the two sessions on each side agreed on the full
three-way grade in 195, 194 and 192 cases for writer, comparison and reference
respectively. They shared an underlying model. These are diagnostics of flawed
English and missing distinctions in the reference.

In the “other changed proposals” condition, 21 endings matched a reference and
both readers endorsed only 16 of those. Five further different endings were
endorsed. The comparison was the earlier rule, which kept the source's meaning
on seven. The wide rule gained 17 and lost three relative to that rule on this
reading.

**Exploratory check after scoring.** Given how few exact answers were recovered
in the most demanding conditions, we asked two further sessions to read all of
those successes, mixed with the same number of misses sampled in digest order
within each condition. They saw neither condition nor success labels. Both used
the same model and gave identical grades on all 92 pairs. Their agreement does
not imply the judgments are certain. These samples deliberately overrepresent
exact hits.

| Condition                                                                       | Exact answers endorsed | Other answers endorsed |
| ------------------------------------------------------------------------------- | ---------------------: | ---------------------: |
| At least three new positions originally required, wide answer                   |                    9/9 |                    4/9 |
| Same requirement, extra two words given, first guess missed even after trimming |                  23/23 |                   4/23 |
| Common origin, no direct offer and at least one new position required           |                  11/14 |                   0/14 |

The 23 gains while supplying extra words are the same 23 in the final row of
[the comparison with two more words](README.md#what-if-two-more-words-are-given).
The [selection script](recoveries.py) and [ratings](recoveries.tsv) are separate
from [the main judgments](judgments.tsv).
