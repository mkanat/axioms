# Does recursive conditioning benefit from more articles?

With both sides visible on the same 1,500 gaps, growing the index from one to 94
million tokens gave full search 194 more correct answers. Adjacent voting
gained 271. **At 94 million tokens, full search recovered 521 words and adjacent
voting recovered 573.** Searching deeper did help when it overturned an earlier
answer. The net loss against one level came from filling gaps where that level
abstained.

## What changed?

All totals use the adjacent vote when a rule abstains. “Direct” gives correct
answers over cases where full search spoke before fallback. “Conflict” counts
questions where decisive subsets identified different words. The final column
counts gains and losses for full search against one level at that size.

| Visible | Index | Adjacent | Most matches | One level | Full |      Direct | Conflict | Gains / losses |
| ------- | ----- | -------: | -----------: | --------: | ---: | ----------: | -------: | -------------: |
| Both    | 1M    |      302 |          169 |       316 |  327 |   221 / 655 |      169 |        30 / 19 |
| Both    | 10M   |      413 |          235 |       420 |  403 | 356 / 1,112 |      536 |        59 / 76 |
| Both    | rest  |      573 |          393 |       533 |  521 | 492 / 1,415 |    1,156 |      103 / 115 |
| Left    | 1M    |      242 |          144 |       243 |  250 |    81 / 185 |        7 |         10 / 3 |
| Left    | 10M   |      307 |          201 |       302 |  303 |   143 / 306 |       26 |        13 / 12 |
| Left    | rest  |      448 |          318 |       444 |  428 |   216 / 512 |       69 |        19 / 35 |

The largest two-sided panel shows where the differences came from.

- A decisive subset gave the author's word on 640 gaps, up from 243 at 1M. The
  rule selected it on 492. Only seven targets were missing from the index.
  Letting each label come from a separate use of the Mass admitted multiple
  answers for 1,411 of the 1,415 chosen paths, with a median of 708 candidates.
- Full search spoke on 892 gaps that one level left open, winning 65 and losing
  94 against fallback. It reversed 127 earlier choices, winning 38 and
  losing 21. This [distinction](../condition/revision.md) survived scaling on
  these two-sided gaps. With only the left context there were just two
  reversals. Against two levels full search won nine and lost nine.
- Full search won 110 and lost 162 against adjacent voting. Requiring every
  decisive answer to agree reduced direct coverage to 259 and tied adjacent
  voting with 15 wins and 15 losses. Accepting a single source article gave 516
  correct answers across all 1,500.
- From 1M to the largest index full search gained direct answers on 779 gaps and
  lost them on 19. Including fallback it won 256 and lost 62 against its 1M
  version. Adjacent voting won 332 and lost 61.

The separate 59 official test articles gave a different two-sided result. At the
largest size full search got 28, one level 24 and adjacent voting 23 (full
versus adjacent won eight and lost three). With left context only the totals
were 17, 18 and 19. These are small counts. Even the larger comparison measures
one ordering of articles, with possible topical overlap and copied text. The
gaps are conditional on a known internal alphabetic position. Exact agreement
with one writer says little about acceptable alternatives, stopping or sustained
writing.

## How much was repeated text?

After scoring, we checked [overlap](overlap.tsv) with the largest index and
applied each exclusion at **all three sizes**, leaving forecasts unchanged. We
also calculated the earlier [revision rule](../condition/revision.md) from the
planned reversal counts. It takes the full answer wherever one level spoke and
the adjacent vote elsewhere. On all 1,500 two-sided gaps this gave 319, 426 and
550 correct. At the largest size it gained 38 and lost 21 against one level but
gained 45 and lost 68 against adjacent voting.

The index contained the exact case-folded paragraph of 29 sampled gaps. All 29
were recovered by adjacent, one level and full search at the largest size.
Excluding every article with **any** shared paragraph removed 328. Among the
remaining 1,172 articles the two-sided results were as follows.

| Index | Adjacent | One level | Full | Revision | Full gains / losses vs adjacent |
| ----- | -------: | --------: | ---: | -------: | ------------------------------: |
| 1M    |      234 |       243 |  252 |      245 |                         53 / 35 |
| 10M   |      324 |       323 |  306 |      328 |                         68 / 86 |
| rest  |      427 |       390 |  375 |      404 |                        80 / 132 |

The largest index still gave 30 gains and 16 losses from revising earlier
decisions. With only the left side visible, adjacent, one level, full and
revision scored 316, 311, 296 and 310. No official test article shared an entire
paragraph.

Whole paragraphs can miss repeated phrases. In a separate check we excluded all
79 gaps where the full 17 tokens including the answer occurred in the index
(`seventeen`). All 79 had been correct under each main rule at the largest size.
Excluding all 123 where the eight left tokens and the answer recurred (`nine`)
left 1,377 gaps. The largest two-sided index then scored 455 adjacent, 416 one
level, 410 full and 435 revision. Full search still won 108 and lost 153 against
adjacent voting. The left-only totals were 329, 325, 309 and 324. The same
exclusions removed three and five official test gaps respectively. These checks
condition on the answer. They cannot distinguish copying from a common
expression.

## What was held fixed?

We kept [the original decision rules](../condition/plan.md) and fixed the
[comparison](plan.md) before scoring. The same 1,500 article IDs, internal
alphabetic gaps and windows serve at all sizes. Each article contributes one
gap. Use the eight preceding tokens and either all eight following tokens or
none. A position label combines the case-folded token and its signed offset,
including punctuation. Training stops at whole articles in corpus order.

| Index | Articles |     Tokens | Alphabetic origins |
| ----- | -------: | ---------: | -----------------: |
| 1M    |      304 |  1,000,757 |            821,614 |
| 10M   |    2,929 | 10,002,546 |          8,210,900 |
| rest  |   26,972 | 94,037,460 |         77,260,766 |

A subset of labels is decisive if every matching origin has the same Mass across
at least two articles. Prefer more articles, then fewer labels, then earlier
evidence. One level allows up to two labels. Two levels allow up to four. Full
search tests every nonempty subset. Each abstention uses the vote among origins
matching the most adjacent positions without skips. Another control votes among
origins matching the most positions anywhere in the window. Both vote by
frequency, breaking ties by corpus order.

The [engine](scale.cpp) shifts occurrence lists within paragraphs. At each
alphabetic origin it records the exact subset of matching labels as a bit mask.
A group contributes to every nonempty subset of its mask. For any question,
intersect the masks of all contributing groups. Asking for this intersection
selects exactly the same occurrences, since all of them have every common bit
and the intersection contains the original question. Consequently the
intersection identifies the state and we can retain a shortest path to each
state. No depth cutoff is needed inside the window. Beyond 16 labels this
particular implementation does not apply. Even here there are 65,535 possible
nonempty subsets per two-sided question.

Artificial cases matched [literal enumeration](../condition/reference.py)
including all 16 labels, high article IDs and crossings between processing
blocks. The [original engine](../condition/cells.cpp) produced byte-identical
replies for all 3,118 prompts on the 304-article index. The larger runs exceed
its 512-document limit. Forecasting all sizes took about 85 seconds with three
CPU workers and 1.90 GiB peak resident memory here.

## Reproduction

Run from the root with [prepared WikiText](../../corpus/README.md), Python 3.12+
and g++ with OpenMP on a little-endian host with four-byte native integers.

```bash
python3 -m unittest ai.training.allpairs.condition_scale.test_scale
python3 -m ai.training.allpairs.condition_scale.prepare
python3 -m ai.training.allpairs.condition_scale.run
python3 -m ai.training.allpairs.condition_scale.check
python3 -m ai.training.allpairs.condition_scale.score
python3 -m ai.training.allpairs.condition_scale.overlap
```

The training and numeric forecast files stay under
`tmp/symbols/allpairs/condition_scale`. The preparation verifies corpus hashes.
The scorer checks the [forecast record](forecast.sha256) before joining labels.
[Results](results.tsv) give direct answers and fallback totals, including paired
changes. [Details](details.tsv) include the shortest decisive path for the
recorded word (`reachable`, zero when absent). [Growth](growth.tsv) reports
cases gaining and losing direct answers across sizes and correctness changes
including fallback.
