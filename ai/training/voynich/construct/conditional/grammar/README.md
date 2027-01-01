# Which choices are grammatical?

**Triples improved grammatical placement in all five full Brown folds.** The
estimated gain was 1.47 percentage points across 733,351 decisions. At
manuscript size the pooled gain was only 0.10 points and varied across samples.
Neither additional depth improved the grammar score.

| English text                  |   Pairs | Triples | Four positions | Five positions |
| ----------------------------- | ------: | ------: | -------------: | -------------: |
| Five manuscript-sized samples | 65.630% | 65.731% |        65.731% |        65.731% |
| Full Brown                    | 83.689% | 85.157% |        85.146% |        85.146% |

For example, the engine in one story “responded as if **he** had been waiting.”
A fifth position changed _he_ to the original _it_. Both readers accepted _he_.
The choice improved exact recovery and added zero grammatical successes. All
three changes at that depth had two grammatical answers.

## What the review measures

[Review plan](plan.md) · [Rubric](rubric.md) · [Questions](sample.tsv) ·
[Two votes per alternative](votes.tsv) · [Lead review](lead.txt)

We returned to the [depth comparison](../depth/README.md). For each held
position the learner sees two words on each side and chooses between the
recorded center and a word of similar training frequency. It can also abstain.
At depth two each surrounding position counts separately. Depth three checks
pairs of surrounding positions around the same occurrence. Four and five add one
more position each. In this review we used the rule with counts throughout.

Both candidates can be grammatical. Under the
[training criteria](../../../../goals.md) the original passes automatically. A
grammatical alternative earns exactly the same credit. Failure, uncertainty and
abstention earn no credit and are reported separately. An improvement can come
from replacing an ungrammatical word or answering a previously unanswered
question. Replacing one grammatical word with another cannot improve this score.

We sampled 3,032 questions from 30 held English groups before any grammar
review. For each question we restored the full original sentence, including
punctuation and the remainder of any shortened excerpt. Only the readers see
that extra context. Four duplicate displays left 3,028 distinct alternatives.
Ten Sol 6.2 agents worked in five pairs. Each read one packet independently with
the candidate marked and no source answer or method identified. The lead read
split cases without the methods or original words. Shared model errors remain
possible. These are model judgments.

## Where the change came from

The two readers agreed on 2,806 of 3,028 alternatives (92.7%). The lead reviewed
all 222 splits. Final grades across distinct alternatives were 1,466
grammatical, 1,542 ungrammatical and 20 uncertain. These are raw review counts,
including words the system never chose.

Estimated outcomes at each depth follow. Counts round independently.

| Text  |        Depth | Attempts |   Exact | Accepted alternatives | Failures | Uncertain | Abstained |
| ----- | -----------: | -------: | ------: | --------------------: | -------: | --------: | --------: |
| Small |            2 |  110,598 |  67,421 |                 5,164 |    8,914 |       281 |    28,818 |
| Small |            3 |  110,598 |  67,519 |                 5,179 |    8,873 |       275 |    28,752 |
| Small | 4 and 5 each |  110,598 |  67,520 |                 5,178 |    8,873 |       275 |    28,752 |
| Full  |            2 |  733,351 | 560,036 |                53,698 |   53,286 |        85 |    66,247 |
| Full  |            3 |  733,351 | 573,273 |                51,229 |   43,200 |        89 |    65,560 |
| Full  |            4 |  733,351 | 573,143 |                51,278 |   43,282 |        88 |    65,560 |
| Full  |            5 |  733,351 | 573,144 |                51,277 |   43,282 |        88 |    65,560 |

On full Brown triples gained an estimated 18,014 successes and lost 7,246. The
gain ranged from 1.22 to 1.98 percentage points across held groups. Using the
first or second reader alone gave pooled gains of 1.45 and 1.42 points. The
paired sampling standard error after review was 0.14 points. Even resolving all
uncertain changes against triples would cost about 0.01 points. A fourth
position cost an estimated 81 successes overall.

At manuscript size the gain was about 551 successes against 438 losses, with a
paired sampling standard error of 0.024 percentage points. The last two samples
supplied most of the gain. Abstentions accounted for about 26% of all attempts
at this scale and 9% on full Brown. These rates apply to English with two
supplied candidates. They do not estimate free generation or the grammaticality
of Voynich.

## Reading the estimates

The [fold results](results.tsv) weight each reviewed question back to its share
of the original decisions. We sampled more heavily where the methods differed,
so raw ballot proportions do not estimate the success rates. The denominators,
exact counts and abstentions are known for the entire experiment. Other counts
are estimates and may be fractional. P, F, U and T stand for accepted
alternative, grammar failure, uncertain and abstention. The valid rival column
counts grammatical alternatives passed over when the original won. The system
makes one choice. A losing word is not necessarily ruled out by the matrix.

Gains and losses compare successive depths on the same questions. The down and
up columns bound the possible change in net gains if unresolved alternatives
pass. The [sampling check](precision.tsv) also repeats the comparison with each
reader in a pair as sole judge. Its standard errors use sampling without
replacement within each decision history, treating digest order as random. They
measure uncertainty from reviewing a subset of these fixed questions. They
cannot measure judge bias or generalization to another corpus. The five excerpt
samples use disjoint documents from the same Brown collection as the large
study.

## Reproduction

With the saved ballots, run these commands at the repository root.

```sh
python3 -m ai.training.voynich.construct.conditional.grammar.score
python3 -m ai.training.voynich.construct.conditional.grammar.precision
python3 -m unittest ai.training.voynich.construct.conditional.grammar.test_review
```

To recreate the blinded packets, follow the
[input instructions](../../english/README.md#reproduction) and run
`python3 -m ai.training.voynich.construct.conditional.grammar.prepare`.
[Preparation](prepare.py) regenerates the manifest and `tmp/mobility/p0` through
`p4`. The manifest identifies the source document, zero-based row among rows
containing alphabetic words and zero-based word index after filtering. A fresh
review needs new reader ballots `a0` through `b4` in the same temporary
directory. Running the [scorer](score.py) with `collect` replaces the votes and
writes `tmp/mobility/disputes`. Replace the lead ballot for those disputes
before scoring a fresh review. The [precision calculation](precision.py) uses
the same judgments.
