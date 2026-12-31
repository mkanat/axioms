# How far can a correct start take us?

[Method](README.md) · [Development](development.md) ·
[Reserved drafts after a mistake](../../free/README.md)

At every nonempty opening of the reserved paragraphs, the writer proposes a
Collection and uses it to choose the next. Until it first diverges from the
author, every position it reaches is also an opening where its decision is
already recorded. Following those decisions gives an exact count of how long the
writer can stay with the author. No one repairs an error or supplies a missing
position. Once the text differs, the [free continuations](../../free/README.md)
show where it actually goes.

## Length changes the result

Both rules can reuse the earlier paragraphs and visible prefix. The direct
article rule uses matching Masses. The combined rule also allows alignments that
change what occupies a position. Both take up to six positions before asking
again. The [primary comparison](plan.md) is at twelve.

| Positions | Eligible openings | Direct article |  Combined |     Net | Net outside long training matches |
| --------: | ----------------: | -------------: | --------: | ------: | --------------------------------: |
|         6 |        31,567,164 |      2,003,956 | 2,072,900 | +68,944 |                           +52,750 |
|        12 |        28,790,146 |      1,203,154 | 1,231,075 | +27,921 |                           +16,769 |
|        18 |        26,161,974 |        859,839 |   873,642 | +13,803 |                            +5,465 |
|        24 |        23,707,439 |        659,039 |   666,442 |  +7,403 |                            +1,028 |
|        36 |        19,346,020 |        426,697 |   429,394 |  +2,697 |                              −731 |
|        60 |        12,596,354 |        206,616 |   206,566 |     −50 |                              −463 |
|       120 |         4,050,689 |         44,471 |    44,469 |      −2 |                              −123 |

[Paired counts](results/test/paired.tsv) require every indicated position
including punctuation, with no End. The final column excludes paragraphs found
whole in training or sharing any run of 32 positions there. On that screen the
combined rule got 217,489 vs 200,720 of 26,652,257 at twelve, then **4,625 vs
5,356 of 17,759,416** at 36. A short gain can become a long loss.

Across all openings at twelve, 53,364 changed from wrong to right and 25,443
went the other way. There were more successes on 9,039 articles and fewer on
3,636. To limit repeated counting of overlapping text, take one fixed offset in
every twelve positions per paragraph. The result was 102,565 vs 100,278 on
2,399,370 disjoint opportunities. Keeping just the first eligible opening per
article gave 46 vs 46 on 67,041. Which positions we sample matters.

## Did we need a second decision?

A twelve-position answer absent from training and all visible text occurred in
[26,633,782 eligible openings](results/test/absence.tsv). The combined writer
recovered 5,860 against four for the direct article writer. Only 1,467 of the
combined successes can be counted as mutually disjoint. Among all 5,860, an
internal adjacent pair was also absent in 1,336 cases. In 931 cases both Masses
in the first such pair were alphabetic and individually known in training. Those
931 cases contain [263 distinct pairs](results/test/adjacent.tsv).

Remove the one success explainable by repeating a trailing Collection in the
opening. In **1,543 of the remaining 5,859**, substituting the direct article
choice at either the first or second step, one at a time, would lose the exact
answer. In 1,428 cases two different kinds of combined evidence were needed. The
[turn comparison](results/test/required.tsv) shows that using the new origin can
do real work twice in one reply. This is a subset selected on success. It cannot
measure how often a new origin will help in advance.

## Which commitments can help?

Using the same combined whole proposals but reopening at every position
recovered 1,214,750 twelves, against 1,231,075 in steps of six. It did better on
a different question, recovering 1,489,100 complete remainders including the
correct End against 1,473,768 of 34,462,828. The
[records](results/test/runs.tsv) include immediate endings.

Suppose an examiner can see the author and choose either combined proposal at
each decision, taking anywhere from one to six of its positions.
[Even this upper bound](results/test/reach.tsv) is 1,293,809 exact twelves,
including 9,450 of the 26,633,782 missing as a unit. Improving when we ask again
has limited scope with these two proposed replies. This calculation uses the
answer only to measure possibility. It is unavailable to the writer.

## What was verified

The two calculation directions agreed over all 34,462,828 openings and 20
combinations. [A second implementation](verify.py) checked a systematic sample
of 1,052 openings, including the timing bounds.
[Private record digests](results/test/primary.sha256) and a
[table guide](tables.md) accompany the counts. Reproduce this pass with

```sh
python3 -m ai.training.prose.combined.chains.run test
python3 -m ai.training.prose.combined.chains.verify test
```

This is the original combined writer. The later
[agreement comparison](../agreement/plan.md) has its own single-decision scores.
Its expanded continuation, interval and live supplements remain at the
[checkpoint](CHECKPOINT.md).
