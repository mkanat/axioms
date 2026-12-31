# What changes when an exchange becomes an origin?

On [one pair](https://en.wikipedia.org/?curid=43823) we read
`American film director`. The
[other author](https://simple.wikipedia.org/?curid=9106) wrote
`American movie director`. On [another](https://en.wikipedia.org/?curid=5950581)
we have `Caribbean film series` opposite
[`Caribbean movie series`](https://simple.wikipedia.org/?curid=54109). The two
Masses immediately outside the changing word agree in each example. The change
between examples supplies evidence of Mobility. One author can write `movie`
where another writes `film`, even with both surrounding words changed. We
counted 995 distinct introductions like this by the first pass.

But the same test accepts
[`club based in`](https://en.wikipedia.org/?curid=3245657) opposite
[`club which plays in`](https://simple.wikipedia.org/?curid=56967). One author
gives the town, the other a league. A plausible shared subject, two matching
neighbors and locally fluent English are compatible with different Meanings.

Extracts here credit the English and Simple English Wikipedia contributors,
linked by article ID. They come from the
[November 2023 introductions](../../corpus/simple/README.md) under
[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). The current
text at each ID may differ.

## New exchanges and new support

The [design](plan.md) starts with 154,231 pairs of same-title introductions. The
ordinary rows contain 9,767,359 tokens, the Simple ones 6,832,334. Together they
have 310,513 distinct case-folded spellings. Start and End bound the
introduction as a whole. Neither a sentence break nor a line of punctuation
inside it restarts a count.

We keep intervals of one to three alphabetic words. Ordinary X and Simple Y
share no word. Each occurs once in its own introduction and is absent from the
other. An article gives the exchange at most one observation. In the first pass
both immediate neighbors have to match. In later passes **one** of them can be a
previously learned exchange from other pages. Each new origin must have at least
two teaching pages with different neighbor pairs in each edition. We publish for
later use on three or more pages with that same variety. All publications remain
available through the final pass.

| Pass | New observations of any X, Y | First publications | With a Collection longer than one word | No observation on any earlier pass | Supporting pages summed over the new publications |
| ---- | ---------------------------: | -----------------: | -------------------------------------: | ---------------------------------: | ------------------------------------------------: |
| 1    |                      285,296 |              2,349 |                                  1,145 |                              2,349 |                                            27,784 |
| 2    |                      354,737 |              1,839 |                                  1,221 |                                701 |                                            11,965 |
| 3    |                       69,661 |                494 |                                    379 |                                 60 |                                             2,641 |

An exchange can take time to qualify. The first pass had already seen **1,394 of
the 2,333** later publications. A further 178 appeared on pass two but needed
the third to qualify. On 199 later publications the immediately preceding pass
even had three or more pages. The new evidence supplied the missing variety. For
`based` ↔ `which plays` a count of 156 in the first pass was insufficient. It
qualified at 159 in the third. At the other extreme 939 publications had no
first-pass observation at all.

A repeated word can belong to many proposals. The resulting 4,682 exchanges
contain 2,068 different Xs and 1,667 Ys. For `located` we have 63 possible
partners. For the Y `was born` we have 104 possible Xs. This is why a claim
about a particular **use** of an expression needs a further test.

The [independent reader](check/README.md) recovered every publication and all
50,928 observations attached to published pairs through pass three. This last
count includes new support for earlier discoveries. Multiple exchanges can occur
on one page throughout these tables.

## A useful origin can make a poor replacement

The first pass observed `footballer` ↔ `player`. In
[`French former professional footballer`](https://en.wikipedia.org/?curid=1437022)
and [`French football player`](https://simple.wikipedia.org/?curid=35744), line
that pair up on the right. Keep `French` on the left. The remaining pieces
suggest `former professional` ↔ `football`. This second-pass exchange alone has
441 pages. It breaks the ordinary designation of a sport and its Simple
counterpart at different places. Editing only the middle could yield
`French football footballer`. The two neighboring changes belong together. Even
the assembled change can lose the information that a career has ended.

For all **60** exchanges first observed on pass three, a
[separate intervention](check/causal/README.md) removed earlier exchanges or
single teaching pages and reconstructed the remaining evidence. The replay
agreed on all 4,848 trials including original baselines. Some single earlier
page was necessary for publication of 39 of the 60. A few examples show the
range.

- `considered` ↔ `thought` helps establish `as` ↔ `to be`, which then exposes
  `described` ↔ `said`. Removing the first proposal leaves only one of the three
  final observations.
- For `is endemic` ↔ `lives` there are 98 final observations. Of these 97 use
  one frame. Removing one page costs publication while retaining those 97.
- `served` ↔ `was born` helps establish `on the` ↔ `in`. This exposes seven
  instances of `UK singles chart` ↔ `Australia`. Banning the first proposal
  erases all seven. A useful inference here would be that authors can choose
  different chart results.

Thus a further pass exposes real additional positions and carries forward errors
of interpretation. Counts measure occurrences on distinct subjects. They can
greatly exceed the number of distinct constructions.

## Can we dispense with the learned origin?

All these runs retain the 2,349 first-pass publications. The [controls](plan.md)
either ease the publication threshold, reach across the changed neighbor to a
more distant equal Mass, or exchange the Simple partners used as teaching
origins within the same interval widths and support band.

| Additional evidence allowed                         | Additional publications | Of 2,333 later main publications recovered | Of 939 with no literal observation | Of 60 first seen in pass three |
| --------------------------------------------------- | ----------------------: | -----------------------------------------: | ---------------------------------: | -----------------------------: |
| Count two pages on the first pass                   |                   2,265 |                                        490 |                                  0 |                              0 |
| Skip one word on the unmatched side of each version |                   2,034 |                                        519 |                                117 |                             15 |
| Skip one to three on each version                   |                  26,164 |                                      1,411 |                                383 |                             33 |
| Three passes with switched origins                  |                     316 |                                        117 |                                 16 |                              1 |
| Three passes with the observed origins              |                   2,333 |                                      2,333 |                                939 |                             60 |

The exact skip can add almost as many pairs from about as many extra placements
(386,452). Most of its choices differ. Letting it jump farther for a match
increases coverage with many more proposals. No column in this table scores
their Meanings. See the [lexical assessment](dictionary.md).

## What if we first have to recognize the subject?

The [independent aligner](../align/direct.md) makes both editions find each
other by positions in separately ordered collections. Use unique reciprocal
choices. On these training rows we compared learning under the recovered
assignments with learning under correct assignments on exactly the same ordinary
inputs. The hidden condition conceals the opening and a number of other clues
during the search, then reveals the entire articles for discovery.

| Search                         | Correct / accepted pairs | Published from search | Published with correct partners | In both | Correctly paired publication witnesses / all |
| ------------------------------ | -----------------------: | --------------------: | ------------------------------: | ------: | -------------------------------------------: |
| Reciprocal                     |        116,928 / 119,049 |                 3,167 |                           3,176 |   3,094 |                              28,974 / 29,346 |
| Stricter reciprocal            |        110,071 / 112,172 |                 3,155 |                           3,165 |   3,084 |                              25,313 / 25,679 |
| Hidden                         |          30,855 / 39,386 |                   767 |                             799 |     651 |                                3,981 / 4,592 |
| Rotate the reciprocal partners |              0 / 119,049 |                   971 |                           3,176 |     203 |                                    0 / 9,853 |

Correctly paired pages account for nearly all witnesses of the visible search.
But even the last run publishes 971 proposals and observes `is` ↔ `was` on 364
pages just in the first pass. Recurrent English wording can survive complete
loss of subject identity. Agreement on a partner's spelling says little about
the quality of an individual placement. [Full counts](results/recovery.tsv) also
give the number of proposed exchanges with fewer than three correctly paired
observations.

## Do independent placements prefer the published partners?

Take X ↔ Y and X' ↔ Y'. Keep their words and compare the two ways of assigning
the Ys. Match the publication round, exact widths, support band, a shared left
or right neighbor at publication and page frequencies within a factor of two.
Exclude any common word among the four terms. This leaves 979 contests using
1,958 exchanges, with 2,724 outside these comparisons. Of 1,958 crossed links
131 also appear in the table.

For each contest **discard every article pair mentioning at least two of the
four terms**. Read X and X' in Simple English, Y and Y' in ordinary English,
opposite to discovery. Gather distinct ordered neighbor pairs around each unique
occurrence. Erase pairs seen around any unique term on any discarded subject.
Compare each possible partnership by the count of surviving common positions
divided by the sum of the two original inventory sizes after discarding
subjects. Prefer the higher sum of scores across both partnerships.

The [common exclusions](shared.md) correct a bias detected in an earlier
[comparison](corroborate.md). These are descriptive training checks. In a
separate repetition all the positions came from 17,580 **different-title**
training pairs with no subject from the same-title cohort. Ties include lack of
observations.

| Subject pool    | Publication round | Original wins | Ties | Switched wins | Same counts with one side read backwards |
| --------------- | ----------------: | ------------: | ---: | ------------: | ---------------------------------------: |
| Same title      |                 1 |           509 |   16 |            30 |                          158 / 211 / 186 |
| Same title      |                 2 |           276 |   24 |            74 |                          113 / 147 / 114 |
| Same title      |                 3 |            45 |    1 |             4 |                             14 / 21 / 15 |
| Different title |                 1 |           399 |  103 |            53 |                            59 / 442 / 54 |
| Different title |                 2 |           215 |   88 |            71 |                            36 / 307 / 31 |
| Different title |                 3 |            29 |   14 |             7 |                               2 / 43 / 5 |

For the different titles, actual partners win 643 contests and lose 131.
Exchange left and right around one term and the totals become 97 and 90. The
second experiment has many more ties. Even with the sides two places away the
signed counts still yield 564 wins and 204 losses. For comparison, counting
which words occur together anywhere on the original subjects already gives 843
wins and 136 losses on these contests. The latter count **includes** discovery
subjects. There is ample evidence of common use here and still a question about
which changes one can safely make.

The [standard replay](reproduce.md) writes the underlying training ledgers.
After that run `python3 -m ai.training.simple.mobility.origins` from the
repository root to regenerate the [pass counts](results/origins.tsv) and the
[breakdown by pass](results/second-use.tsv) of the
[four-term controls](results/disjoint.tsv). This extra breakdown was made after
the controls, using the stored assignments and results. In the pass counts
`support` is at publication, `eventual` includes later pages, `minimum_support`
counts publications with exactly three pages, and `lacked_variety` counts those
already on at least three in the previous pass. The last four columns give
membership in each comparison table.
