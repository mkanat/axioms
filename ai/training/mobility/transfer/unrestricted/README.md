# Three substitutions without requiring novelty

**The program could change three words in 213,479 of 526,570 short paragraphs
(40.54%).** On a random try in an answerable paragraph, blind readers accepted
**1,749 of 2,000 (87.45%)**. Together that gives a grammatical result on the
first try for an estimated **35.45% of all short inputs**, counting the rest as
unanswered or unsuccessful.

The old 0.60% measured eligibility for a particular stress test. Removing the
novelty requirement alone raises coverage to 24.47%. Removing the spacing and
distinct-word conditions as well gives 40.54%.

| What we drew                                     |    Eligible / total | Grammatical / attempts | Rate among attempts | Grammatical first try per input |
| ------------------------------------------------ | ------------------: | ---------------------: | ------------------: | ------------------------------: |
| Random short paragraph, then three positions     |     213,479/526,570 |            1,749/2,000 |              87.45% |                          35.45% |
| Random candidate from the entire short inventory |   5,678,790 choices |            1,713/2,000 |              85.65% |                               — |
| Random raw paragraph, then three positions       | 1,582,106/2,743,963 |            1,288/1,500 |              85.87% |                          49.51% |

A [second reading](#does-drawing-attention-to-the-changes-affect-the-score) with
the target positions marked gave 86.25%, 84.60% and 84.13% among attempts on
those same three samples. Across the two reviews, that gives roughly **35
grammatical rewrites per 100 short inputs** and **85 grammatical rewrites per
100 possible candidates**.

A grammatical candidate is one accepted as written, even if it changes the
Meaning or makes no sense. For instance, the following two paragraphs each had
exactly three mapped positions. Both initial readers agreed on each original and
each change of three words.

| Source                                              | After three changes                                    | Grammar |
| --------------------------------------------------- | ------------------------------------------------------ | ------- |
| The next day he sent back the dish for more butter. | The next day she brought back the dish for more flour. | Pass    |
| He hardly heard the prodigal's farewell.            | He scarcely seen the prodigal's adieu.                 | Fail    |

The first is PG-19 `pg24493` paragraph 406. The second is `pg6848` paragraph
2,660. Both examples were chosen to illustrate the results after scoring. Run
them locally with [the saved map](../scale/mutual.tsv).

```sh
python3 -m ai.training.mobility.transfer.show "The next day he sent back the dish for more butter ."
python3 -m ai.training.mobility.transfer.show "He hardly heard the prodigal's farewell ."
```

## How many inputs can the program change?

We kept the [606 pairs](../scale/mutual.tsv) learned from 100 million PG-19
tokens. Each eligible word has exactly one replacement. The original word alone
selects its partner. In a paragraph with five mapped positions there are ten
ways to change exactly three. With ten mapped positions there are 120 ways.
Every other token stays where it was. The program sees the whole paragraph. This
measures rewriting, with no prefix completion involved.

The [earlier experiment](../compose/books/README.md) selected changes designed
to force three particular relationships to be new. The following counts put that
test in context. Every row starts with the **same 526,570 paragraphs**. The
table removes one condition at a time.

| Permitted edits                                                                                           |  Paragraphs |   Coverage | Choices of three positions |     Books |
| --------------------------------------------------------------------------------------------------------- | ----------: | ---------: | -------------------------: | --------: |
| Earlier test, three different words, two adjacent edits and all three pairs new at their signed distances |       3,166 |      0.60% |                      4,673 |     1,063 |
| Allow previously seen pairs                                                                               |     128,847 |     24.47% |                    945,740 |     1,914 |
| Also allow any spacing                                                                                    |     205,223 |     38.97% |                  4,923,378 |     1,945 |
| Also allow repeated words at different positions                                                          | **213,479** | **40.54%** |              **5,678,790** | **1,947** |

Here a pair means two replacement words at a particular distance and in a
particular order. We [counted these after selection](novelty.tsv). Of 5,678,790
choices, 4,476,880 had zero new pairs, 954,209 had one, 181,559 had two and
66,142 had three. Thus **1,201,910 (21.16%)** had at least one new pair. Zero
new pairs does not imply the whole construction had been seen. Without the
proximity or distinct-word requirements 27,426 paragraphs offered at least one
triple with all three pairs new.

### How much do the source filters matter?

We also ran the count on every supplied paragraph in all 2,000 books. The
earlier source filter retained 540,623 paragraphs of 6–45 tokens, initial
capital and separate final period, question mark or exclamation point. Removing
every occurrence of repeated paragraphs in this slice and exact training matches
left 526,570, across 1,975 books. All counts preserve the supplied tokens, case,
punctuation and paragraph breaks.

| Number of edits available | Short, unique, outside training |      All supplied paragraphs |
| ------------------------- | ------------------------------: | ---------------------------: |
| At least one              |        350,383/526,570 (66.54%) | 2,033,066/2,743,963 (74.09%) |
| At least two              |        272,691/526,570 (51.79%) | 1,785,558/2,743,963 (65.07%) |
| At least three            |        213,479/526,570 (40.54%) | 1,582,106/2,743,963 (57.66%) |

[Full census](coverage.tsv). These are counts of opportunities. An input can
offer many bad choices or just one good choice. We counted each input once in
coverage regardless of the number of candidates. Under the task of making three
changes, 313,091 of the short inputs and 1,161,857 of the raw inputs received no
proposal. The raw population contains longer passages, duplicates, headings,
dialogue and damaged text.

## How many of the alternatives are grammatical?

The generator fixed each replacement without looking at the new paragraph. We
chose positions at random to measure ordinary use, with no opportunity to retry
or reject an output. The [planned samples](plan.md) distinguish two ways of
counting. If we draw a paragraph first, each answerable input receives the same
weight. If we draw a three-position combination directly, each possible
candidate receives equal weight. The median number of mapped positions was five
on the first draw method and nine on the second.

| Sample                 |  Pass | Fail | Unclear | Both readers failed | Books | Interval for acceptances |
| ---------------------- | ----: | ---: | ------: | ------------------: | ----: | -----------------------: |
| Short, paragraph first | 1,749 |  249 |       2 |                 209 |   882 |             85.57–89.17% |
| Short, candidate first | 1,713 |  287 |       0 |                 244 |   838 |             83.67–87.48% |
| Raw, paragraph first   | 1,288 |  211 |       1 |                 171 |   880 |             83.58–87.95% |

[All counts](results.tsv) · [Intervals and denominators](estimates.tsv). Every
designated attempt changed exactly three tokens. There were zero exact
reproductions of the input and zero abstentions after eligibility. Even counting
only failures on which both initial readers agreed rules out the 95% target in
all three samples under the planned test.

That gives an estimate of **4.86 million grammatical choices out of 5.68
million** in the short inventory. On a single try per input, the intervals
including unanswered paragraphs are 34.69–36.15% on short inputs and
48.19–50.71% on raw inputs. A longer passage has more chances to offer three
editable positions. The median length among tested raw inputs was 61 tokens,
compared with 31 for the short ones. We did not exhaustively grade all
alternatives to see which paragraphs have at least one good answer. A failed
first try can still have a different good alternative.

In a descriptive [check on repeated words](word-counts.tsv), 1,502 of 1,756
uniformly drawn candidates that changed three different words passed (85.54%).
For three positions involving a repeated word, 211 of 244 passed (86.48%). The
overall rate is therefore close to the rate for three distinct substitutions.

### Were the originals already defective?

We mixed in the same originals without showing them to the readers of their
changed variants. They were controls, excluded from the generated counts. On
short inputs, 1,980/2,000 originals passed. Of those 1,980, **1,744 (88.08%)**
also passed with all three changes. Of the 20 remaining originals, five passed
after editing. On raw inputs the corresponding counts were 1,464/1,500,
1,280/1,464 and eight of the remaining 36. The difference remains large when we
restrict the comparison to originals the readers accepted. See
[paired counts](comparisons.tsv).

### How often was the result new?

With no novelty filter, 484 of the 2,000 short paragraph draws still had at
least one new replacement pair at its resulting distance. Of these, 424 passed,
compared with 1,325/1,516 where all three pairs had been seen at those
distances. On the separate candidate draw, the counts were 382/449 and
1,331/1,551. Only 25 and 21 draws, respectively, had **all** three pairs new.
These breakdowns are descriptive. The small groups cannot establish the effect
of novelty.

### What if we change only the earlier novelty condition?

Keeping three different source words and at least two adjacent edits, we took
one triple per book by the [previous priority rule](../compose/books/plan.md).
It chose three consecutive positions in 1,694 of 1,914 qualifying titles.
**1,669/1,914 (87.20%)** passed, 242 failed and three were unclear. The first
600 eligible books gave 524/600. A further 86 of 2,000 books lacked this kind of
triple.

Matching exactly the 600 titles tested before gave 512 passes after removing the
novelty requirement versus 527 previously. The selections gained 55 and lost 70
passes. They chose different paragraphs in 569 books and different edits in 30
of the other 31. The rule's effect on the chosen text includes which passage was
selected. This comparison cannot measure whether prior exposure helped a given
set of words fit the same sentence.

## What did the grammar review establish?

Two GPT-6.2 Sol readers at high effort independently judged each unmarked text
using the [grammar rubric](rubric.md). They did not see which words changed, the
source answer, other versions, or the selection rule. Both agreed on a definite
result for 13,516 of 13,894 distinct texts. The 360 disagreements and 18 joint
uncertainties each received a fresh GPT-6.3 Astra decision at medium effort,
blind to the votes. The two extra items in [the review log](reviews.tsv) reflect
a ballot corrected while the packets were being built. We matched every item to
the actual text presented. The first two readers ultimately agreed on both extra
items. The third reader agreed too, and we excluded the two surplus votes.

For the first 1,000 short paragraph draws, we tested each edit by itself.
**2,839 of 3,000** individual changes passed. Of these 1,000 draws, 863 had
three successful single changes. The triple passed in 844 of those 863 (97.80%).
Of the 134 draws with a failed single, 22 passed as triples. The three remaining
draws with uncertain singles all passed as triples. This is a diagnostic. No
reader decision was available to the generator.

The earlier 519/523 (99.24%) after all singles passed came from the stress test
in [600 books](../compose/books/README.md). The word map cannot tell in advance
which single edits readers will accept. Readers can also disagree about one
phrase across multiple versions of a paragraph.

### Does drawing attention to the changes affect the score?

We noticed inconsistent judgments and [specified a second reading](recheck.md).
Fresh readers saw brackets around the target positions. The words, edits and
criteria stayed fixed. In the controls the brackets marked three unchanged
words. This time there were 9,994 distinct [marked displays](marked.tsv) across
10,000 draws. Of these, 297 received different votes and 13 two uncertainties.
We used the same independent review procedure for all 310.

| Same draws                             | Unmarked passes |        Marked passes | Both passed | Lost | Gained | Marked failures | Marked unclear |
| -------------------------------------- | --------------: | -------------------: | ----------: | ---: | -----: | --------------: | -------------: |
| Short inputs                           |     1,749/2,000 | 1,725/2,000 (86.25%) |       1,693 |   56 |     32 |             271 |              4 |
| All short candidates sampled uniformly |     1,713/2,000 | 1,692/2,000 (84.60%) |       1,662 |   51 |     30 |             308 |              0 |
| Raw inputs                             |     1,288/1,500 | 1,262/1,500 (84.13%) |       1,239 |   49 |     23 |             235 |              3 |
| Single changes                         |     2,839/3,000 | 2,830/3,000 (94.33%) |       2,808 |   31 |     22 |             169 |              1 |
| Short controls                         |       993/1,000 |            994/1,000 |         993 |    0 |      1 |               6 |              0 |
| Raw controls                           |         490/500 |              492/500 |         489 |    1 |      3 |               7 |              1 |

[Paired comparison](marked-changes.tsv) · [Second results](marked-results.tsv) ·
[Ballots](marked-votes.tsv) · [Third decisions](marked-reviews.tsv).

Counting inputs with no available triple, the second reading estimates 34.97%
grammatical first tries for short inputs and 48.51% for raw inputs. The
estimates in the opening table use the original protocol. These are two readings
of the same examples. Their difference gives an indication of sensitivity to the
judges and presentation. It is separate from the sampling intervals.

The second panel accepted **836 of 853** triples (98.01%) after accepting all
three singles. Only **five of the first 19** apparent combination failures
recurred. Eleven lost a single and three passed completely. The second panel
found 12 others. See the [full comparison](transitions.tsv). For example, in
`pg41139` the first panel accepted “Who was to effort to preserve” in a single
edit and rejected “Who is to effort to preserve” in the triple. The second panel
did the reverse. Both panels were unanimous on each of these two phrases. We can
measure how often readers accept the whole result more reliably than we can
attribute a failure to an interaction between the changes.

## Reliability and replay

The [plan](plan.md) fixed the populations, sample sizes, random streams,
comparisons and thresholds before judging. The training rule already existed.
Its thresholds were chosen in earlier exploration inspired by
[the example word pairs](../scale/examples.md). That limits claims about new
words and different corpora. The books are held out from training and reused
from the prior experiment to keep the denominator fixed.

Sampling was with replacement. The same display received one decision even if it
occurred in several draws. Per-draw randomness here comes from choosing an input
and three positions, with the text and judgments treated as fixed. The
[exact binomial limits](intervals.py) have 98⅓% individual confidence, using 5%
family error across the three random samples. This does not require different
books in every draw. It covers sampling error within the specified populations.
Shared vocabulary, related books, similar editions, a shared model family and
reader errors limit generalization.

We retained the earlier practical target of 95% grammaticality. A sample of
2,000 needs at least 125 definite failures to reject that target, or at most 76
nonpasses to support it. At 1,500 those thresholds are 97 and 55. Against 10%
definite failures or 1% nonpasses, all four tests have over 99.9999% power under
this sampling model. Small differences between panels are descriptive. The
target is separate from statistical confidence.

Run from the repository root to reproduce the tables from the saved votes,
without downloading the corpus.

```sh
m=ai.training.mobility.transfer.unrestricted
python3 -m "$m.score"
python3 -m "$m.recheck"
python3 -m "$m.test_intervals"
python3 -m "$m.test_unrestricted"
```

To rebuild the inventories and shuffled texts from
[prepared PG-19](../../../corpus/README.md), use the commands below. Full
paragraphs remain under `tmp/`. The [draws](draws.tsv) give each book ID,
zero-based paragraph and token indices, original fingerprint and display
fingerprint. The [earlier decisions](previous.tsv) come from the original book
ballots. `packets prepare` recreates the 42 anonymous packets. `packets review`
and `packets collect` are for new grading with local ballots, and are
unnecessary for replay. The first and second readers used files `aN` and `bN`
for packet `pN`. The third used `cN` for `rN`. In [the votes](votes.tsv) an item
such as `03.0025` denotes packet 3, zero-based line 25, displayed as `002.5`.
The review column uses its own packet numbering. The second panel used 32
packets under `tmp/mobility-unfiltered/marked/` and the same file names. The
[novelty labels](sample-novelty.tsv) record each short draw's count of new pairs
and distinct words. They never entered the proposal or the review.

```sh
m=ai.training.mobility.transfer.unrestricted
python3 -m "$m.generate"
python3 -m "$m.novelty"
python3 -m "$m.packets" prepare
python3 -m "$m.packets" prepare --marked
python3 -m "$m.score" --previous
python3 -m "$m.score"
python3 -m "$m.recheck"
```
