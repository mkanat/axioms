# When part of a changed interval recurs

The [main study](../README.md) compared two ways of moving a changed Collection.
One transfers the entire new interval wherever the entire old one recurs. The
other also pairs individual Masses by position **inside** intervals of equal
width. It still prefers the longest match and leaves a conflicting
correspondence alone. Both use the same earlier paragraph and the
[same interval boundaries](../propose.py).

The second procedure recovered **671 of 9,147** test targets with new word
sequences. The first recovered 636. Across all 26,900 screened requests their
order reversed, at 3,988 against 4,205.

## Try an example

These two paragraphs are adapted from
[test article 51685](https://en.wikipedia.org/?curid=51685), rows 676291
and 676295. The second opening stops after position 17. Only the earlier row
supplying the transfer is shown.

```sh
printf '%s\n' \
  'b. Sam would not try that. - The negation not appears as a postdependent of the finite auxiliary would.' \
  'b. Tom could not help. - The negation not appears as a postdependent of the' |
  python3 -m ai.training.parallel.articles.suggest
```

The repeated interval is only `would`, which occupied the second position of
`Sam would`. Its counterpart in `Tom could` is `could`. The program therefore
has two proposals.

| Option         | Proposed ending                            |
| -------------- | ------------------------------------------ |
| `--emit reuse` | `finite auxiliary would . <paragraph-end>` |
| `--emit split` | `finite auxiliary could . <paragraph-end>` |

The second matches the author. The sequence `finite auxiliary could` was absent
from training, every preceding paragraph of this article and the visible prefix.
The article happens to discuss grammar. The words in the example are ordinary
observed Masses to the procedure.

A [counterexample](https://en.wikipedia.org/?curid=995311) comes from row
1473246, cut 18. An earlier opening in row 1473240 has `21 May 1788` where the
new one has `4 November 1789`. The old ship name Apollon corresponds to Jupiter.
Transferring the name alone gives the correct `Jupiter again in May 1795 ,`.
Replacing May with November in this later date spoils the answer. Shared
position inside one Collection need not license replacing that position in a
different Collection.

## Where the extra recoveries came from

Both controls were fixed in the [original plan](../PLAN.md). The following
paired breakdown is **post hoc**. We compared individual outcomes after seeing
the totals. A win means only the procedure using internal positions succeeded, a
loss only the whole interval transfer. The last columns give net change after
dropping the ten largest articles or the most helpful one.

| Test group                     | Requests | Wins | Losses |  Net | Better pages | Worse pages | Drop ten | Drop best |
| ------------------------------ | -------: | ---: | -----: | ---: | -----------: | ----------: | -------: | --------: |
| Screened                       |   26,900 |  101 |    318 | −217 |           32 |          70 |     −178 |      −231 |
| New sequence                   |    9,147 |   44 |      9 |   35 |           13 |           3 |       27 |        24 |
| Remaining requests             |   17,753 |   57 |    309 | −252 |           22 |          70 |     −190 |      −263 |
| New and first selected cut     |    3,911 |   15 |      3 |   12 |           11 |           3 |        8 |         9 |
| New and five lowercase words   |    4,046 |   24 |      6 |   18 |            6 |           2 |       13 |         7 |
| New and twelve lowercase words |    1,130 |    4 |      0 |    4 |            1 |           0 |        4 |         0 |

On development, adding internal positions cost 144 recoveries overall, and
gained 15 on new sequences. On test the latter gain persisted after the article
removals and on first selected cuts. On openings with twelve lowercase words it
came from one article alone. Against the other internal position rule, `direct`,
the five additional new recoveries turned into a loss of six after dropping the
single most helpful article.

These groups use the author's continuation to ask where a procedure worked. The
new-sequence test cannot decide which procedure to use when writing.

## How many new suggestions did each procedure issue?

For this second post hoc check, [count every proposal](offers.py) from the
original earlier paragraph on the same 26,900 openings. Count a suggestion as
new if its run of two or more alphabetic words was absent from training and all
visible text. The recovery itself still requires agreement on all positions
through six or End, ignoring case. The new proposal count includes wrong
answers. The article count covers just the exact recoveries.

| Procedure                                          | New suggestions | Exact | Articles | Exact share |
| -------------------------------------------------- | --------------: | ----: | -------: | ----------: |
| Whole intervals, `reuse`                           |           6,745 |   636 |      124 |       9.43% |
| Internal positions too, `split`                    |           9,166 |   671 |      134 |       7.32% |
| Absolute columns                                   |          18,057 |   497 |      100 |       2.75% |
| Partial repeats in equal-width intervals, `direct` |           8,972 |   666 |      130 |       7.42% |
| Left edge                                          |          13,122 |   626 |      128 |       4.77% |
| Right edge                                         |          12,730 |   597 |      124 |       4.69% |
| Move the whole interval on a partial repeat        |          15,769 |   649 |      129 |       4.12% |
| Projected neighbors                                |           7,765 |   560 |      116 |       7.21% |
| Whole intervals plus two-page revision             |           6,669 |   638 |      126 |       9.57% |

Allowing internal positions gained 35 new recoveries at the cost of 2,421
additional new proposals. A smaller fraction matched the author exactly. The
[full table](offers.tsv) includes development and test, with the counts of
distinct sequences and of absences in each source. To save one pass over
training, the scan combined the two sets of lookup strings after prediction. It
checked 101,160 strings, re-read 23,797 positive matches in 19,881 training
paragraphs, and reproduced every whole-interval count in the
[earlier audit](../ISSUED.md).

## Reproduction

After the [main study](../REPRODUCE.md), compare
[development](dev.components.tsv) and [test](test.components.tsv).

```sh
for split in dev test
do
  python3 -m ai.training.parallel.articles.results.components --split "$split"
  cmp "tmp/symbols/parallel-articles/results/$split.components.tsv" \
      "ai/training/parallel/articles/results/$split.components.tsv"
done
python3 -m ai.training.parallel.articles.results.offers
cmp tmp/symbols/parallel-articles/results/offers.tsv ai/training/parallel/articles/results/offers.tsv
```

The text examples adapt the linked articles by English Wikipedia contributors,
November 2023, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
