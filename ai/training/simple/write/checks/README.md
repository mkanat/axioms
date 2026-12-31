# Checking where to resume in a different account

Suppose an invented ordinary account says _Adora (east of Port Clay) is a small
town._ The Simple account has reached _Adora_. Are the next words `( east`, or
`is a`? Moving by a fixed number of positions may work when all the
parenthetical remarks have the same length. Finding the far edge would allow the
position of `is` to change. The training rule treats punctuation like any other
token.

The [paper](../../../../symbols.md#alignment-of-collections) takes the two ends
of a Collection and the distances observed between them as evidence about
Mobility. Here the ends are the actual case-folded spellings at both ends of a
possibly omitted stretch. Their ordered pair is the **key**. The number of
positions from the first end through the last, including both, is the **width**.
The [writer](../design.md) can continue generating text. This separate check
asks what we can recover just by choosing a position in the supplied ordinary
paragraph and reading from it.

## How the check works

We used the [paired introductions](../../../corpus/simple/plan.md) for the same
subject, training on 154,231 equal-title pairs. At every nonempty Simple
opening, including completed paragraphs, align its longest matching ending with
the ordinary paragraph. No match gives no proposed move. Let `u` be the next
ordinary position. A possible move to `d` skips 2 to 64 tokens, leaving an
actual word at `d`. Keep the earliest possible end of each spelling. Compare
three continuations on exactly the same questions.

- **Literal** reads from `u`.
- **Usual width** reads from `u` plus the most frequent positive training width
  for the key. A tie uses the earliest supporting article. A position beyond End
  abstains.
- **Observed end** reads from `d`, just beyond the matching pair of ends in this
  particular article.

The [original check](plan.md) counts only the first opportunity for a key on
each training article. A success requires a change of first word and two
matching positions at `d` through any earlier End. Require at least three
supporting articles, success on more than half of all first opportunities for
that key and at least two successful widths. Evaluation below counts **exactly
two real positions**, including punctuation, unless indicated. Questions with
one or no author tokens left remain in the separate checks of the next position
and agreement through End. All data are counts. Many openings overlap.

## What development revealed

The independent pass screened 10,270 keys with enough possible successes. Just
30 survived the first-opportunity check. Comparing the two placements directly
on training articles, and allowing a third wording to give neither position a
vote, retained 152 keys. The [second test](competition.md) calls this `rival2`
and the original `all2`. All other author wordings still count in the evaluation
denominator.

| Calibration rule         | Keys | Pairs attempted | Literal | Usual width | Observed end |
| ------------------------ | ---: | --------------: | ------: | ----------: | -----------: |
| Majority at one position |  349 |           1,897 |     317 |          48 |           68 |
| Majority at two          |   30 |              48 |       4 |          31 |           36 |
| Majority at three        |   21 |              40 |       4 |          25 |           30 |
| Two positions competing  |  152 |             920 |     124 |          81 |          123 |

Each row counts exact author pairs on that rule's own proposed moves. Across all
369,728 calibration openings with two positions left, the original rule improved
on literal continuation by **32 pairs**. Literal continuation on its own
recovered 119,690. The choice to move at all mattered greatly. Taking the
observed end on every `rival2` proposal gained 45 and lost 3 pairs against the
usual width. Against literal copying it gained 123 and lost 124. Moving the
selected end one place earlier or later gave just 1 or 2 correct pairs. The
right edge on its own qualified for no transfers, so its control always returned
to `u`.

The [check of repeated opportunities](returns.md) helped explain this. Use
`rival2` at each key's **first eligible occurrence per article**, which is where
training observed it. This recovered 109 pairs to literal copying's 71. On later
uses it recovered 14 to copying's 53. Repeating a proposal from the same
ordinary position accounted for 33 of those 39 net losses. Development showed
the same direction with a gain of 7 on first opportunities and a loss of 6 on
repeats.

Even on first opportunities, the actual distance mattered. A **supported width**
had at least one positive training article with these same two ends at this
distance. A previously unobserved width could still occur between two familiar
ends.

| First eligible `rival2`      | Pairs attempted | Literal | Usual width | Observed end |
| ---------------------------- | --------------: | ------: | ----------: | -----------: |
| Dev, supported width         |              94 |      12 |          18 |           23 |
| Dev, unseen width            |              72 |       8 |           0 |            4 |
| Calibration, supported width |             362 |      25 |          69 |           99 |
| Calibration, unseen width    |             343 |      46 |           3 |           10 |

This division prompted the [last check](support.md). Does the advantage of using
the observed end persist at a supported width **different** from the usual one?
What happens if we also require a new interior and a new first word after it?
These were development observations used to pose that question.

## When the inside changed

For supported widths different from the usual one, recovering the immediate pair
was much easier at the actual end than at the usual distance. An ordinary
literal continuation was still competitive. The
[calibration breakdown](results/competition/calibrate/support.tsv) shows where
the advantage stopped.

| Calibration subset                                  | Pairs attempted | Literal | Usual width | Observed end |
| --------------------------------------------------- | --------------: | ------: | ----------: | -----------: |
| Different supported width                           |             185 |       9 |           0 |           30 |
| Both moving alternatives have two available tokens  |             161 |       8 |           0 |           29 |
| Neither introduction found among earlier paragraphs |             184 |       9 |           0 |           29 |
| Both ends entirely alphabetic                       |              60 |       3 |           0 |           14 |
| Either end includes a number                        |              73 |       4 |           0 |           14 |
| New omitted sequence                                |             163 |       9 |           0 |           24 |
| New first word after it                             |              80 |       4 |           0 |            1 |
| Both new                                            |              73 |       4 |           0 |            0 |

Subsets overlap. _New_ means absent from the positive training observations for
this key. Removing any one key, or any one spelling at the right edge, left at
least 27 of the 30 gains over the usual distance. Only four of the 185 requested
author pairs were absent from all training introductions. Neither moving
alternative recovered any of those four. For a longer span, ignoring tokens
without a letter or number, the observed end recovered 4 of 179 eligible
six-token continuations, the usual width 0 and literal copying 6. These
questions support a narrower interpretation. An observed width can help us
locate the start of a familiar short expression across a change of interior
words.

On [development](results/competition/dev/support.tsv) the corresponding
different-width count was 5 exact pairs against 0 for the usual distance and
**7** for literal continuation, out of 46. None of the 23 cases with both parts
new gave an exact recovery. With different article titles the evidence was
sparse. On [development](results/competition/different-dev/support.tsv) none of
the three continuations worked on any of three questions. On
[calibration](results/competition/different-calibrate/support.tsv) literal
continuation and taking the observed end each recovered 1 pair out of 9. These
development comparisons prompted narrower checks. They are not independent
replications of a single prediction.

## Status of the comparison

The [sealed methods](before.sha256) cover the four plans, both placement and
scoring code and 33 synthetic checks. In the original comparison, the
independent ledger agreed byte for byte with all 60 proposals across the four
development cohorts, including the absence of proposals on the different-title
development set. All 12,597 placements including controls in the ten diagnostic
conditions also agreed when replayed from the same frozen training tables using
a second Python version and a different hash seed. Paired reserve and test data
remain closed for this check.

## Limits of a literal span

The source itself imposes a limit. Of 369,728 calibration author pairs, 206,576
never appeared as such in the ordinary introduction. Of these, 49,175 used two
spellings present in the introduction but never adjacent in the right order.
There were 198,974 pairs absent from both the ordinary introduction and the
supplied Simple opening. For these, generating an exact continuation would
require more than resuming from an existing place in those texts.

Each successful phrase here was necessarily present in the source. It can be new
relative to the training introductions. It still comes from the supplied
article. An exact pair can be punctuation, a repeated expression or a
coincidence. These observations by themselves do not establish shared Meaning,
the truth of an assertion or a general ability to write a continuation. The
[full writer](../design.md) addresses additional questions.

[Replay instructions and column definitions](reproduce.md) describe the
[original tables](results/calibrate/groups.tsv) and
[additional tables](results/competition/calibrate/support.tsv). The two
implementations share the hypothesis, data and decision rules. This is an
arithmetic check on the same observations. The later comparisons use separate
evaluation cohorts.
