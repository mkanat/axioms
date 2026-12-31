# How much comes from a few repeated constructions?

Repeated templates in many articles could make the [opening gain](../README.md)
appear broader than it is. We count each minimal frame once, then ask what
remains when the busiest frames are removed. This is [a follow-up](plan.md)
prompted by the development results. No prediction changes.

A minimal frame uses **two positions right after X and three immediately before
the cut**, leaving a variable interval between. Nearby cuts often share the two
positions but have different final three positions. As a broader grouping, keep
just that initial pair. Also group by the training article of the earliest
supporter of the winning vote, and by the article being written. A single
winning vote can draw support from many training articles.

## Development

The original writer switched 618,438 times. On 557,730 such cuts with six real
positions available, there were 8,807 gains and 4,253 losses against One. Of
those gains 3,060 recovered six positions absent from training. The following
gives **numbers of groups**. Up and down count the sign of total gains minus
losses in each group. The last two columns give the smallest number of groups
containing at least half of all gains and of the recoveries absent from
training, ranking separately for each measure.

| Group by                             |  Groups |    Up |  Down | With unseen recoveries | Half of gains | Half of unseen recoveries |
| ------------------------------------ | ------: | ----: | ----: | ---------------------: | ------------: | ------------------------: |
| Initial pair after X                 |   3,831 |   595 |   216 |                    337 |        **10** |                    **11** |
| Minimum frame                        | 187,196 | 5,872 | 2,653 |                  2,168 |     **1,843** |                   **638** |
| Earliest supporting training article | 354,330 | 3,967 | 2,779 |                  1,040 |           856 |                       250 |
| Recipient article                    |  46,619 | 3,341 | 1,923 |                  1,012 |           748 |                       255 |

Several common initial pairs account for many improvements. A pair can begin
many distinct constructions. If we consider the separated five positions
together, the gains have a much wider spread.

### Count the first opportunity

Take the first switch of each group before requiring six ordinary positions. The
last column allows a group to contribute one switch per recipient article.

| Group by           | With six | Gains | Losses |        Net | Unseen recoveries | Net once per group and recipient |
| ------------------ | -------: | ----: | -----: | ---------: | ----------------: | -------------------------------: |
| Initial pair       |    3,579 |   185 |     36 |       +149 |                94 |                           +1,046 |
| Minimum frame      |  167,621 | 3,210 |  1,106 | **+2,104** |             1,572 |                           +4,796 |
| Supporting article |  322,668 | 2,800 |  1,949 |       +851 |               653 |                           +1,136 |
| Recipient article  |   43,059 | 1,258 |    459 |       +799 |               409 |                             +799 |

Within first paragraphs the first switch per frame gains 2,320 and loses 565.
Within later ones it gains 1,074 and loses 649. An initial frame can contribute
to both counts. Restricting to returns gives 2,218 gains and 484 losses.
Restricting instead to paragraphs without a training copy or a shared
32-position run gives 2,662 gains and 787 losses.

### Remove 100 groups altogether

Order groups by all issued switches. As separate checks, order by net sixes or
by recoveries absent in training. The latter two use answers **in hindsight**.
We count remaining switches with six ordinary positions available and the change
in exact sixes on these cuts.

| Group by           | Remaining after busiest 100 | Net after busiest 100 | Net after best 100 | Unseen recoveries after top 100 by that measure |
| ------------------ | --------------------------: | --------------------: | -----------------: | ----------------------------------------------: |
| Initial pair       |                      70,067 |            **+1,838** |               +616 |                                             576 |
| Minimum frame      |                     527,678 |            **+4,597** |             +3,358 |                                           2,318 |
| Supporting article |                     551,890 |                +4,281 |             +3,476 |                                           2,280 |
| Recipient article  |                     542,911 |                +4,571 |             +3,537 |                                           2,343 |

The first-per-frame and remaining-after-100-frame comparisons both retain the
gain. Different frames can still come from one sentence form. This check
measures concentration in observed Masses at the chosen positions. It cannot
establish a count of underlying grammatical constructions.

## Reproduce

First run [the transfer](../reproduce.md), including `compare` and `score` with
the all-cut report saved to `<split>.total`. Then, from the repository root, run

```sh
p=ai/training/prose/opening/families
sha256sum -c "$p/design.sha256"
sha256sum -c "$p/freeze.sha256"
python3 -m unittest ai.training.prose.opening.families.test_measure
python3 -m ai.training.prose.opening.families.measure dev
python3 -m ai.training.prose.opening.families.measure test
```

For the pilot use `dev --pilot`. [The program](measure.py) checks each frame
against the actual Masses and each article grouping against the independently
published scores. All files are under `tmp/symbols/prose/opening/families/`.
[Group totals](results/dev.groups) give each denominator and count for all
switches, then for the first per group (`first_`) and first per group and
recipient (`article_`). The `first` and `later` panel names concern the
paragraph position. In the [removals](results/dev.rest), `dropped` gives the
number excluded and all other measurements concern the remainder. The `novel`
ranking uses recoveries of unseen sixes. In both reports `unseen` counts
available sixes absent from training and `recovered` counts those exactly
written.
