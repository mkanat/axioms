# Can we recognize the same Meaning in two uses of a word?

**Sometimes.** We gave the system four occurrences of one spelling. Two express
one Meaning and two another. There are three ways to pair them. Which pairs
belong together?

On 9,661 questions the strongest of the main Brown comparisons got **43.86%**
credit. Chance is 33.33%. On 3,859 questions where no two uses shared even one
immediate neighboring word, it got **35.97%**. The distinction is much harder to
recognize when the written clues change.

[Plan](plan.md) · [Question selection](questions.py) · [Scoring](run.py) ·
[Replication](repeat.py) · [Brown results](results/brown.tsv) ·
[First book results](results/books.tsv)

## One decision about `work`

Here are the two visible neighbors of each occurrence from four different held
documents, with punctuation and nonalphabetic tokens dropped. The common
spelling is `work` in all four.

| Document | Before      | After | Other words seen between those neighbors in training |
| -------- | ----------- | ----- | ---------------------------------------------------: |
| ck20     | on          | from  |                                                   14 |
| ch09     | development | to    |                                                    3 |
| cl15     | his         | took  |                                                    4 |
| cf33     | of          | which |                                                  129 |

Place each use at zero. For each row, collect the other words that occurred at
+1 from the left word and −1 from the right **in the same occurrence**. Compare
two such sets by the fraction of their union they share.

Only two of the six comparisons had a common witness. The last two rows both
admitted `life` (1/132). The first and last both admitted `it` (1/142). Thus the
joint rule narrowly preferred grouping the last two together, leaving the first
two together. That agrees with SemCor's noun senses 3 and 1 respectively.
Allowing the two positions to come from separate occurrences had favored putting
the first and last together.

We selected this example after scoring. It shows how little evidence can decide
a question. No direct witness linked the first two rows. These observations
license a choice between three partitions without supplying a definition of
`work`.

## What did the examiner know?

We used the [same Brown documents](../README.md) as the other experiments.
[SemCor 3.0](https://github.com/nltk/nltk_data/blob/gh-pages/packages/corpora/semcor.zip)
supplies the examiner's sense numbers. Its README describes a mapping of earlier
annotations to WordNet 3.0. We skip zero, missing or multiple sense numbers and
named-entity annotations. Only single alphabetic forms and lemmas with tag `NN`
or `VB` qualify. We require a matching five-word window unique in the filtered
Brown document and among eligible annotated windows. The two outer words used in
that check are invisible to the comparison.

Within each held group require the same spelling, lemma and tag. For each two
senses take the first matched occurrence per document and reading. Construct
quartets using four distinct documents, taking exclusive documents first, then
breaking ties in hash order. Do not reuse a document within that sense
comparison. Other comparisons can reuse evidence and even occurrences. There are
885 spellings overall and 524 in the no-shared-neighbor subset. The pairing
procedure receives only the three possible partitions of four frames. It has no
access to definitions, tags or document names when scoring. It gets the
two-plus-two constraint from us.

Training never includes a held document. Drop exact normalized held rows of five
or more words from training as well. Use each of the five small training samples
on the **same full set of held questions**, then the larger Brown training
partition. Repeat with disjoint batches of 1,218 PG-19 books. These are
different evidence sources for the same exam. They cannot be counted as
independent tests. [Brown sizes](results/brown-sizes.tsv) ·
[Book sizes](results/replicate.tsv)

## Separate positions and joint witnesses

Following the [previous spelling study](../../../../senses/README.md), exclude
the question word from every substitute set. A comparison with an empty union
receives zero evidence. Add the Similarities of the two pairs in each partition
and split credit among tied leaders.

- **Separate** adds the overlap for the left neighbors to that for the right.
- **Intersection** compares sets of substitutes fitting both neighbors, even if
  witnessed in two different occurrences.
- **Joint** compares sets of substitutes witnessed with both neighbors at once.
- **Base** uses intersection, breaking ties by separate sides and then the
  number of identical neighbors on corresponding sides.
- **Joint first** uses joint evidence with the full base rule on ties.
  **Reversed** swaps the neighbors in the joint lookup only.

| Training evidence        | Questions           | Separate |   Base | Joint first | Reversed |
| ------------------------ | ------------------- | -------: | -----: | ----------: | -------: |
| Manuscript-sized samples | All                 |   43.58% | 40.64% |      40.54% |   40.56% |
| Full Brown folds         | All                 |   43.86% | 40.31% |      39.60% |   39.39% |
| First 1,218 books        | All                 |   43.77% | 39.64% |      40.08% |   39.08% |
| Manuscript-sized samples | No common neighbors |   35.42% | 34.91% |      34.99% |   34.86% |
| Full Brown folds         | No common neighbors |   35.97% | 35.68% |      35.55% |   35.86% |
| First 1,218 books        | No common neighbors |   36.28% | 36.33% |      37.21% |   35.35% |

Exact neighbor matching alone earned 42.34% overall. It tied on every
no-common-neighbor case. In full Brown, joint first improved on the base on 638
questions and lost ground on 706. The no-common-neighbor subset gave 224 gains
and 229 losses. On the first books those counts became 906 and 864 overall, 417
and 383 on the subset. This difference between sources prompted the replication.

## What repeated across the books?

The [three batches](results/replicate.tsv) total 240,662,445 alphabetic tokens.
With no common neighbors, joint first exceeded the base in every batch. Against
separate sides alone the advantage depends on how we count.

| Batch |      Words | Separate |   Base | Joint first | Improved vs base | Worsened |
| ----- | ---------: | -------: | -----: | ----------: | ---------------: | -------: |
| 1     | 81,312,945 |   36.28% | 36.33% |      37.21% |              417 |      383 |
| 2     | 79,170,401 |   36.10% | 36.25% |      37.16% |              419 |      384 |
| 3     | 80,179,099 |   36.18% | 36.49% |      36.64% |              388 |      382 |

With equal weight per question, joint first gained 0.82 percentage points over
separate sides on this subset, averaged across the batches. With equal weight
per spelling it **lost 0.47 points**. Across 524 spellings, 157 improved and 153
worsened. The rest had equal total scores. The spelling `took` alone accounted
for 40% of the net gain. [Sensitivity check](results/sensitivity.tsv)

As a further check on [confidence](results/consensus.tsv), require the same
unique pairing from the joint rule in every book batch, with a common substitute
for **each** proposed pair every time. This answered 3,622 of 9,661 questions
and got 1,561 right (43.10%). On those same questions separate sides scored
46.56%. Without common neighbors it answered 829 of 3,859 and got 329 right
(39.69%), against 38.44% from separate sides.

Requiring the separate sides also to agree uniquely in every batch left **1,126
correct out of 2,284 answered**, with 7,377 abstentions. Restricting to the
disjoint contexts gave 187 correct out of 452 answered, with 3,407 abstentions.
This last filter was added after seeing the replication. Agreement across
different training sources still leaves substantial uncertainty about the
particular Meaning.

## Reproduction

Prepare [Brown and PG-19](../../../../corpus/README.md) and the
[shared folio assignment](../README.md). The annotation archive is checked
against its SHA-256 digest. Run from the repository root.

```sh
mkdir -p tmp/voynich/conditional
curl -fLsS https://raw.githubusercontent.com/nltk/nltk_data/gh-pages/packages/corpora/semcor.zip -o tmp/voynich/conditional/semcor.zip
python3 -m unittest ai.training.voynich.construct.conditional.uses.test_uses
python3 -m ai.training.voynich.construct.conditional.uses.run
python3 -m ai.training.voynich.construct.conditional.uses.run --books
python3 -m ai.training.voynich.construct.conditional.uses.repeat
```

In each score table divide summed `sixths` by six times summed `n`. The small
sets make five runs per question. `macro_sum` adds the mean scores of the
spellings in that fold. Compare all gains and losses to `base`. The consensus
file uses `both` for two supported pairs and `cross` for agreement also with
separate sides. Divide `separate_eighteenths` by eighteen times the number
answered for the separate-side score averaged over the three batches.
