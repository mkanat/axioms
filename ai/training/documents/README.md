# What does a whole document tell us about a word?

`winter` and `summer` both occur one position before `evenings`, `sun` and
`months`. Within four tokens, they share 113 of 848 observed combinations of an
origin and a signed distance. `winter` and `snow` share only 66 of 630. Across
whole documents, `winter` appears with `snow` in 11 of the 60 files containing
either word, compared with 15 of 93 for `summer`. On that measure `snow` wins.

These are two different questions to ask about Meaning. Which other symbols can
stand in similar places? Which symbols tend to appear in the same discussion? On
these texts, keeping both answers exposes conflicts that a single score
conceals.

## What counted as evidence?

We use the [paper’s signed positions](../../symbols.md) on Brown training text,
case-folded with punctuation. Each of the 396 source files is a document here,
typically an excerpt. Together they have 45,583 sentences and 919,318 tokens.

- In a **sentence**, number tokens within that sentence.
- In a **document**, number tokens continuously across sentence boundaries. The
  longest file has 2,587 tokens.
- For **sentence steps**, number the sentences in the document. Every token
  within a sentence gets that sentence’s coordinate. Zero displacement means the
  words appear in the same sentence.

For a word `x`, keep each distinct pair `(b, i − j)` where `x` was at `i` and a
third Mass `b` at `j` in the same unit. To compare two words, divide the size of
the intersection of their sets by the size of the union. Empty evidence scores
zero. For the local comparison, keep only positions ±1 through ±4. Each sign and
distance must match exactly. For **unit overlap**, compare sets of units
containing each word by the same fraction. These comparisons and scales are
experimental choices.

The [frozen probes](../meaning/probes.txt) specify which questions to ask and
how to score them. Exclude all four probe words from the choice of `b` in each
quartet. That keeps shared positions distinct from looking up the words against
each other. Each quartet yields eight directional comparisons. Of the 128
quartets, two lack a word (`shark` or `petal`). Count all their decisions as
ties. Percentages give ties half credit. The [readings](../meaning/README.md)
are judgments by an assistant. Decisions within each quartet are related.

## How far should an alignment reach?

| Evidence                                        | Wins | Ties | Losses | Score on 1,024 |
| ----------------------------------------------- | ---: | ---: | -----: | -------------: |
| Ratio of smaller to larger occurrence count     |  536 |   22 |    466 |         53.42% |
| Same sentences                                  |  390 |  442 |    192 |         59.67% |
| Same documents                                  |  608 |   67 |    349 |         62.65% |
| Sentence, all token positions                   |  604 |   16 |    404 |         59.77% |
| Sentence, 1–4 tokens                            |  624 |   17 |    383 |         61.77% |
| Document, 1–4 tokens                            |  632 |   16 |    376 |         62.50% |
| Document, 5–16 tokens                           |  576 |   16 |    432 |         57.03% |
| Document, 17–64 tokens                          |  548 |   16 |    460 |         54.30% |
| Document, 65–256 tokens                         |  548 |   16 |    460 |         54.30% |
| Document, 257+ tokens                           |  554 |   16 |    454 |         54.88% |
| Document, all token positions                   |  560 |   16 |    448 |         55.47% |
| Document, keep third Masses and erase positions |  627 |   16 |    381 |         62.01% |
| Document, all sentence steps including zero     |  587 |   16 |    421 |         58.11% |
| Document, 1–4 sentence steps                    |  611 |   16 |    397 |         60.45% |

Allowing local matches to cross sentence boundaries changed the score from
61.77% to 62.50%. Pooling every signed displacement in the file weakened the
result. Even keeping only the identities of the third Masses gave better
decisions than matching all their exact displacements. After permuting tokens
inside each document the all-position score was 54.39–55.37%, while the 1–4
token score fell to 52.54–54.49%. After moving intact sentences between
same-length slots, the 1–4 sentence-step score was 56.45–58.20%. These ranges
cover three permutations each. At zero sentence steps, the evidence is exactly
the set of third Masses in the same sentences, with token displacements erased
(622 wins, 16 ties, 386 losses, 61.52%).

A shared local position can also have witnesses in **different documents**.
Divide files by even and odd order in the training stream. Compare the even
observations of one word to the odd observations of the other and vice versa,
adding both intersection counts and both union counts before dividing. This gave
596 wins, 18 ties and 410 losses (59.08%). Comparing within halves gave 629
wins, 16 ties and 379 losses (62.21%).

## Equal amounts of evidence

As a follow-up, compare three words using the same number of occurrences of
each. Let `k` be the smallest of their counts. For every pair of `k`-occurrence
subsets, count the shared documents and the union of documents. Divide the total
shared count by the total union count. Repeat for local signed positions. The
[exact counting routine](../meaning/run.py) avoids enumerating the subsets. A
document containing `f` of a word's `n` occurrences appears in
$\binom{n}{k}-\binom{n-f}{k}$ subsets. The score for a pair can now change with
the third word.

For example, `dog`, `cat`, and `truck` occurred 63, 20 and 49 times. The
unadjusted local comparison favored `truck` (61/581 versus 35/443 for `cat`).
Matching 20 uses per word narrowly reversed the answer (0.0818 for `cat` versus
0.0804 for `truck`).

| Question                              | Decisions | Document overlap | Local Mobility | Correct when both agree |
| ------------------------------------- | --------: | ---------------: | -------------: | ----------------------: |
| Same kind                             |       256 |           82.62% |         75.39% |                 165/181 |
| Near synonyms                         |       256 |           79.30% |         70.31% |                 143/159 |
| Same role                             |       256 |           47.07% |         69.53% |                  77/113 |
| Same side of an opposition            |       256 |           53.91% |         51.17% |                  76/135 |
| All                                   |     1,024 |           65.72% |         66.60% |                 461/588 |
| Direct associate, subset of same role |       128 |           36.72% |         64.06% |                   26/51 |

On all 1,024 comparisons, document overlap gave 640 intended answers, 66 ties
and 318 contrary answers. Local Mobility gave 674 intended answers, 16 ties and
334 contrary answers.

In the question about `doctor`, document overlap favored `patient` over `lawyer`
(0.0715 vs 0.0511). The local comparison favored `lawyer` (0.1205 vs 0.1014). On
the four choices with a directly associated alternative in each quartet testing
roles, local positions scored higher than document overlap in 19 quartets, lower
in five, and tied in eight.

For `big`, both measures favored `little` over `large`. Similar places and
shared topics can describe opposites.

Answering only when both measures strictly preferred the same word gave 78.40%
correct on 57.42% of all decisions. Giving the 436 abstentions half credit gives
66.31%, about the same as using local positions alone. Agreement worked
particularly well on kinds and near synonyms (308/340). It was unreliable when
the alternative was a direct associate (26/51).

### Separating word order from shared topics

Each cell gives the mean score across ten shuffles of the matched comparisons,
with the range in parentheses. Each shuffle has 1,024 decisions.

| Shuffle                             |      Document overlap |        Local Mobility |
| ----------------------------------- | --------------------: | --------------------: |
| Move intact sentences between files | 54.02% (50.59–59.52%) | 64.95% (63.87–66.02%) |
| Shuffle tokens within sentences     |      65.72% unchanged | 55.03% (52.83–57.23%) |
| Shuffle tokens within documents     |      65.72% unchanged | 51.88% (49.56–54.30%) |
| Shuffle tokens across the corpus    | 49.22% (45.56–52.49%) | 48.13% (45.17–50.34%) |

All controls preserve token counts and every sentence and document length.
Reassigning intact sentences to slots of the same length moved more than 99% of
them to a different document in every run. That move kept the local score close
to its original value and reduced the document score. Shuffling inside sentences
did the reverse. Similarity measured by document overlap can therefore give
additional evidence, but the directly associated examples show why it cannot
substitute for Mobility.

## Do the results hold on new questions?

The matched comparisons, agreement rule and sentence steps were explored after
seeing the original results. We then applied those rules unchanged to a
[second panel](../meaning/replication.txt). All 512 questions are new, though 72
of its 256 words recur from the first panel. Brown training text lacked at least
one word in 14 of 64 quartets, giving 112 automatic ties.

| Evidence                      | Wins | Ties or abstentions | Losses | Score on 512 |
| ----------------------------- | ---: | ------------------: | -----: | -----------: |
| Document, all token positions |  216 |                 112 |    184 |       53.12% |
| Document, 1–4 tokens          |  241 |                 119 |    152 |       58.69% |
| Document, all sentence steps  |  228 |                 112 |    172 |       55.47% |
| Document overlap, equal uses  |  199 |                 179 |    134 |       56.35% |
| Local Mobility, equal uses    |  259 |                 119 |    134 |       62.21% |
| Require agreement, equal uses |  141 |                 320 |     51 |       58.79% |

With equal numbers of uses, requiring agreement gave **141/192 correct (73.44%)
on 37.50% of questions**. It gave 90/107 on kinds and near synonyms, 13/28 on
roles, and 38/57 on oppositions. With a directly associated alternative, local
Mobility scored 59.38% and document overlap 35.16% across 64 questions. The
distinction between shared positions and associated topics persisted. Exact
scores, particularly for opposites, varied across the panels.

## Reproduce

Run from the repository root. The first command
[prepares the corpus](../corpus/prepare.py) and can be skipped if the Brown
split is already in place.

```bash
python3 -m ai.training.corpus.prepare
python3 -m unittest ai.training.documents.test_run
python3 -m ai.training.documents.run --matched --repeats 10
python3 -m ai.training.documents.run --repeats 3
python3 -m ai.training.documents.run --replication --matched --repeats 0
python3 -m ai.training.documents.run --replication --repeats 0
```

`--repeats 0` skips the shuffles. The matched run takes seconds. The full matrix
run takes several minutes. Seeds start at zero for each kind of shuffle. The
files under `tmp/symbols/documents/` give exact fractions for every comparison.
In `observed-document.tsv`, `origins` ignores displacement and `witness`
requires at least one matching signed position per shared origin. Both divide by
the number of distinct origins in the union.
