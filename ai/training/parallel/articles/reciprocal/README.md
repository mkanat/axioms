# How much is learned by checking both origins?

The two-page procedure changed just **88** of 26,900 test answers after
screening. It turned 41 misses into exact recoveries and spoiled four correct
answers, for a net of 37. The other 43 changes left both answers wrong. The
[full list of decisive changes](CASES.md) shows the scope of that gain. **All
the successful changes involved places**. The generator was given no place
labels and no dictionary.

## How to keep the proposed word fixed

Suppose a moved interval replaces X with Y. A nearby occupant Z is still
unchanged. The [original experiment](../PLAN.md) can look up placements at Y and
propose replacing Z with W. A strict majority for W on two or more training
pages is its first test. All counts are by distinct page and candidate spelling.
The ranking can consider several signed positions, widths and surrounding
boundaries. The procedure can also ask about Z at X, and about the two crossed
placements W at X and Z at Y.

If a test rejects the first proposal, re-running the full procedure may choose
another candidate. Here we [keep the same proposal](score.py) and ask which
checks stop harmful changes. Every comparison with the earlier text starts from
its agreement answer. A win means the revision exactly recovered the author
through six positions or End, while the earlier suggestion missed. A loss is the
opposite. Both can miss.

Our [diagnostic plan](PLAN.md) followed observations of the development results
and the number of test interventions. The test outcomes for this comparison were
still hidden. It changes no forecasts or evidence. All cases below are from the
same overlap-screened openings as the main experiment. Repeated cuts on one
article can move together.

| Fixed revision or comparison                 | Cases | Changed | Wins | Losses |  Net | Better pages | Worse pages |
| -------------------------------------------- | ----: | ------: | ---: | -----: | ---: | -----------: | ----------: |
| No further conditions                        |   703 |     702 |   75 |    173 |  -98 |           16 |          60 |
| Old majority                                 |   197 |     197 |   61 |     49 |   12 |           15 |          20 |
| No crossed observations                      |   352 |     352 |   49 |     59 |  -10 |           13 |          26 |
| Both conditions                              |    93 |      93 |   42 |      3 |   39 |           11 |           3 |
| Both and at least two old witnesses          |    73 |      73 |   35 |      3 |   32 |           10 |           3 |
| Also no rivals                               |    20 |      20 |   11 |      1 |   10 |            4 |           1 |
| Rejected by the two-page conditions          |   630 |     629 |   40 |    170 | -130 |           10 |          61 |
| Full procedure with new selection            |    88 |      88 |   41 |      4 |   37 |           10 |           3 |
| Alternative after a rejection                |    15 |      15 |    6 |      1 |    5 |            2 |           0 |
| Full procedure against fixed two-page choice |    88 |      15 |    6 |      1 |    5 |            2 |           0 |

One of 703 majority decisions made no visible difference after folding case and
clipping. Requiring an old majority and no crosses kept 93 revisions. Of those,
42 recovered the author and three spoiled an exact answer. Requiring a second
old witness dropped 20 revisions, including seven wins and no losses. More
evidence did not always help.

The original two-page procedure looks for another qualifying revision if the
first is rejected. It did that 15 times here, gaining six and losing one. These
alternative changes account for the difference between 32 and 37 net recoveries
and affected the net on just two articles.

## Why the two checks together matter

Separate **all** new-origin majority proposals into disjoint groups according to
whether Z had an old majority and whether both crosses were absent. No threshold
on the number of old pages applies in this table.

| Conditions present      | Cases | Wins | Losses | Net |
| ----------------------- | ----: | ---: | -----: | --: |
| Neither                 |   247 |    7 |     68 | -61 |
| Only absence of crosses |   259 |    7 |     56 | -49 |
| Only old majority       |   104 |   19 |     46 | -27 |
| Both                    |    93 |   42 |      3 |  39 |

Only the group with both observations made a net gain. The group with an old
majority but a crossed placement lost 27. The group without crosses but also
without an old majority lost 49. Their difference from the 39 gained under both
checks is why it is worth observing the earlier origin again. In development the
group with both observations had 15 wins and five losses. Each other group had
more losses than wins.

## How selective was that evidence?

For the first two rows below, retain only pairs of new-origin counts represented
on both sides of the fixed two-page check. The two counts are the number of
pages with W and the total number of page and spelling pairs, respectively. The
[measured table](test.tsv) also reports each individual combination. The
remaining rows separate the signed positions and require a word absent from the
earlier proposal and every visible position in this article for the missing-word
comparison.

| Subset                        | Cases | Wins | Losses | Better pages | Worse pages |
| ----------------------------- | ----: | ---: | -----: | -----------: | ----------: |
| Same new counts, accept       |    20 |    9 |      2 |            5 |           2 |
| Same new counts, decline      |   136 |    7 |     40 |            3 |          21 |
| Fixed, change to left         |    13 |    5 |      1 |            2 |           1 |
| Fixed, change to right        |    60 |   30 |      2 |            8 |           2 |
| Fixed, introduce missing word |    37 |   20 |      3 |            6 |           3 |
| Full, change to left          |    16 |    5 |      2 |            2 |           2 |
| Full, change to right         |    72 |   36 |      2 |            8 |           2 |
| Full, introduce missing word  |    46 |   24 |      3 |            7 |           3 |

The overlapping counts leave 20 accepted decisions and 136 declined ones. Their
net results have opposite signs. The comparison still allows different numbers
of cases at each combination, different words, different openings and different
articles. It does not establish causality. Changes to the left gained three with
the full procedure, on two better and two worse articles. There is little
support here for generalizing the leftward gain. In the 46 changes supplying a
missing word, 24 recovered the author and three lost a match.

The literal audit of all 95 raw test decisions gave 179 distinct positive
questions with 358 verified page witnesses, and 184 absence checks. On
development, 87 decisions gave 156 positive questions with 312 witnesses and 167
absence checks. Training absences are relative to a particular corpus, the
prescribed frame and the cue exclusion.

## Re-reading the records

The program questions only the two origins under comparison. It excludes all
training paragraphs containing the last three Masses of the prompt in order
consecutively. The [literal audit](check.py) replaces the
[variable interval code](../unknown.cpp) with four exact searches per original
two-page intervention. Require the claimed old and new placements on at least
two different training pages each. Then drop the optional boundary requirements
and require the two crossed placements to be absent.

The counts include every original two-page decision before applying the overlap
screen. Equal literal questions are checked once. Each positive question
supplies two page, paragraph and position records, both verified against the
source text. A training page may supply evidence for more than one question.
This check verifies support and absence. It shares the training data with the
interval code and does not independently measure every rival occupant. The
[separate consistency checks](../consistency.py) confirm that every recorded
question omits the actual final triple of its prompt and that the stored answer
contains the claimed revision at its declared position.

Run after the [main study](../REPRODUCE.md).

```sh
sha256sum --check ai/training/parallel/articles/reciprocal/freeze.sha256
base=ai.training.parallel.articles
for split in dev test
do
  python3 -m "$base.reciprocal.check" --split "$split"
  python3 -m "$base.reciprocal.score" --split "$split"
  python3 -m "$base.consistency" --split "$split"
done
```

The [development](dev.tsv) and [test](test.tsv) tables give every nonempty
group. Zero in both `target_pages` and `target_pairs` indicates an aggregate.
For the other rows those columns hold the two new-origin counts under
comparison. Page averages and deletion checks here use the active cases in each
group. The [main comparison](../results/pairs.tsv) uses all screened requests
for that calculation.
