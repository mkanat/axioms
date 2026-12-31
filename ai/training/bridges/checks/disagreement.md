# When does dividing by frequency change the choice?

On the [main panel](README.md), raw counts and normalized shares pick the same
unique pairing in 402 of 410 sets. We went back to the entire pool to find
decisions that can distinguish the rules. We chose this check after seeing the
main result.

## Where the rules disagree

Each pair has a count $c$ of utterance frames with exactly those two occupants.
Raw uses $c$ and Normalized uses $c/(f(x)+f(y)-c)$, where $f$ is the number of
appearances in A. Both score a pairing by its weaker pair.

| Decision before priority selection                 |    Sets |
| -------------------------------------------------- | ------: |
| No pairing with evidence for both pairs            | 374,119 |
| Both choose the same unique winner                 |  88,852 |
| Raw ties and includes the unique Normalized winner |   9,293 |
| Raw ties and excludes the unique Normalized winner |     120 |
| Both tie with positive evidence                    |       4 |
| Both choose unique, different winners              |   3,570 |
| Total                                              | 475,958 |

For example, the first clear disagreement in the mixed panel's digest order
contains _extremely_, _highly_, _really_ and _very_. Raw pairs _extremely_ with
_really_ and _highly_ with _very_. They share 12 and 5 narrow frames. Normalized
pairs _extremely_ with _highly_ and _really_ with _very_. They share 1 and 637
narrow frames. The smaller share for this second pairing, $1/1577$, exceeds the
first pairing's $5/29322$. The remaining pairing has no narrow frame for
_highly_ and _really_.

## Disjoint sets

Keep just the 3,570 clear disagreements. In the
[mixed panel's order](../plan.md), take each set whose words have not yet
appeared in a selected set. This gives 105 sets. Of their 420 words, 360 also
occur on the main panel. The new comparison reuses the same books.

Each pairing offers two word exchanges to check against development and test
links. A pair gets one hit if it appears as the only change between two
utterances linked directly or through at least two shared translation languages.
Missing links provide no affirmative evidence either way. For the book checks
use the original position rule, with each donor making the same offers under
both assignments. A hit requires two C books.

| Test                         | Opportunities per rule | Raw hits | Normalized hits | Sets favoring Normalized | Equal | Favoring Raw |
| ---------------------------- | ---------------------: | -------: | --------------: | -----------------------: | ----: | -----------: |
| Linked exchanges             |                    210 |       17 |              20 |                       14 |    80 |           11 |
| Followers from 398 donors    |                  1,858 |      720 |             707 |                       39 |    19 |           47 |
| Predecessors from 396 donors |                  1,836 |      764 |             765 |                       49 |     9 |           47 |

All 105 sets supplied offers in both directions. The two assignments shared no
predicted adjacency within either direction. Neither rule wins all three checks.

To see how much depends on the chosen sets, repeat the same selection with 100
alternate orders. Prefix the text used to compute each digest with `0/` through
`99/`. Each sample kept 102 to 115 sets, with a median of 108. The samples
overlap. The differences below measure sensitivity to the order of selection.
Each difference is the Normalized hit rate minus the Raw rate in percentage
points.

| Test             | Orders favoring Normalized | Equal | Favoring Raw | Minimum | Median | Maximum |
| ---------------- | -------------------------: | ----: | -----------: | ------: | -----: | ------: |
| Linked exchanges |                         53 |    11 |           36 |   −4.72 |  +0.45 |   +5.56 |
| Followers        |                         77 |     0 |           23 |   −3.02 |  +0.95 |   +5.44 |
| Predecessors     |                         59 |     1 |           40 |   −3.73 |  +0.26 |   +4.79 |

## Counting the repeated predictions

All 3,570 clear disagreements together use just 1,089 words. A single adjacency
can appear on different sets' lists, even under different rules. How we count
those repeats changes the result.

| Test             | Opportunities per rule | Raw hits | Normalized hits | Raw hits / distinct predictions | Normalized hits / distinct predictions | Distinct predictions shared |
| ---------------- | ---------------------: | -------: | --------------: | ------------------------------: | -------------------------------------: | --------------------------: |
| Linked exchanges |                  7,140 |      597 |             772 |                     215 / 2,690 |                            182 / 2,738 |                       1,133 |
| Followers        |                 65,723 |   25,174 |          25,976 |                 13,445 / 34,434 |                        12,260 / 33,062 |                       9,882 |
| Predecessors     |                 64,768 |   27,675 |          27,742 |                 14,593 / 33,998 |                        13,129 / 32,706 |                       9,749 |

Counting each offer gives Normalized a lead on followers of 39.52% to 38.30%.
Counting each distinct predicted adjacency once gives Raw a lead of 39.05% to
37.08%. The latter comparison has different denominators because the rules reuse
different predictions. The links and predecessors also change direction. These
observations give us little basis for preferring one rule across tasks.

## Reproduction

After the main study has built its position tables, run the commands below from
the repository root. The check builds separate temporary neighbor tables,
verifies that both predictions are absent in A and B and looks up their C
witnesses in the book index. It leaves the original files unchanged.

```bash
python3 -m ai.training.bridges.checks.disagreement
python3 -m unittest ai.training.bridges.checks.test_disagreement
```
