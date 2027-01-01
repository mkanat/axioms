# Can shared placements distinguish related Meanings?

**In five manuscript-sized English samples, keeping pairs of positions together
lost to comparing individual positions in every sample.** With much more text
the paired positions helped on one dictionary check in all five folds. The gain
was inconsistent when we checked first senses. Agreement across disjoint
training documents also proved a poor guide to which relationships to trust.

[Plan and follow-ups](plan.md) · [Position sets](positions.py) ·
[Examiner](grade.py) · [Scores by fold](choices.tsv)

## One decision

Consider `time`, `decade` and `sense` from sample 0, fold s0. This example was
chosen after inspection. All three occur after `the`. The last two have
comparable counts (14 and 10), end in `e` like `time` and share between 5% and
10% of their combined immediate positions with it.

Align each occurrence at zero as in
[Similarity from Symbols](../../../../../symbols.md#4-combining-the-matrices).
Keep positions one and two places to either side in the sentence. Count distinct
positions shared with `time` and divide by the number seen with either word.

| Compare with `time` | Literal positions | Pairs in one occurrence | First training half, pairs | Second half, pairs |
| ------------------- | ----------------: | ----------------------: | -------------------------: | -----------------: |
| `decade`            |            10/129 |                   3/258 |                          0 |              2/131 |
| `sense`             |             9/127 |                   4/250 |                      1/128 |              3/128 |

The literal positions favor `decade`. For a pair we need two origins at the same
signed offsets in one occurrence of each word. Both `time` and `sense` have
`the` at −1 together with `that` at +1. Both also have `in` at −2 together with
`that` at +1. The pair comparison favors `sense`, even when repeated separately
in each half. WordNet credits `decade`.

One occurrence can supply six pairs. Those six observations depend on each
other. A recurring phrase can make the choice stable even when the proposed
relationship fails the independent check.

## Compare the same alternatives

Among X’s immediate positions, find the one occupied by the most eligible words.
Require Y and Z to have occupied it too. Each alternative shares at least one
more immediate position with X. Match Y and Z on training count band (2–3, 4–7,
8–15 and so on), number of first and last signs matching X and immediate overlap
with X in five percentage point bands. Use words observed at least three times.
On full Brown use at least 32 occurrences and the top 256 alternatives by
immediate overlap including ties. The initial full Brown test used s0. This
changes eligibility as well as text size. Full Brown reuses the documents of the
smaller samples.

WordNet grades noun spellings. Exactly one alternative shares a sense or an
immediate parent with X. We also repeat with only first senses. The words in the
text may have other senses or serve other functions. Neither the scores nor the
positions use the dictionary or tags.

Use intersection over union throughout. **Immediate** keeps ±1 alone.
**Literal** adds ±2. **Cartesian** forms all pairs from distinct offsets,
including those seen separately. **Shuffled** permutes each column among
occurrences of the same word, preserving every count including gaps, and forms
pairs within these artificial rows. **Joint** keeps the original rows.

| English noun check    | Comparisons | Immediate | Literal | Cartesian | Shuffled |  Joint |
| --------------------- | ----------: | --------: | ------: | --------: | -------: | -----: |
| Small, any sense      |   1,167,544 |    51.16% |  53.50% |    53.72% |   51.55% | 52.84% |
| Small, first senses   |     106,136 |    52.67% |  55.59% |    55.65% |   52.06% | 53.60% |
| Full s0, any sense    |     305,005 |    54.20% |  57.99% |    57.46% |   58.56% | 61.27% |
| Full s0, first senses |      36,762 |    62.34% |  66.88% |    66.42% |   62.98% | 65.69% |

Give ties half credit. Average comparisons for each X, then average across X,
folds and samples with equal weight at each step. Small joint scores on the
first row ranged from 52.41% to 53.63% across the five document-disjoint
samples. Joint trailed literal by 0.58 to 0.77 percentage points. With identical
training counts for Y and Z the first row gives 52.81% against 53.33% literal.
The planned test of a consistent gain failed.

Counting comparisons directly, joint corrected 120,447 literal errors and
reversed 121,430 correct choices on that row. It broke 20,137 literal ties,
getting 10,941 right (54.33%). But it also tied on 202,157 previously correct
answers and 178,168 previously wrong ones. Overall it tied on 34% of the
comparisons. In the full Brown any-sense check it tied just 732 times, corrected
61,490 errors and reversed 52,566 correct choices.

### Does the larger result survive a change of documents?

After seeing s0 we [repeated](extend.py) the full Brown noun checks with each of
the other four groups withheld in turn. These training sets overlap. The
[results](extension.tsv) measure sensitivity to which documents we remove.

| Full Brown, s1–s4 | Comparisons | Immediate | Literal | Cartesian | Shuffled |  Joint |
| ----------------- | ----------: | --------: | ------: | --------: | -------: | -----: |
| Any sense         |   1,167,943 |    54.54% |  59.33% |    58.95% |   58.78% | 60.81% |
| First senses      |     143,619 |    61.25% |  66.38% |    65.81% |   61.90% | 66.63% |

Joint beat every control on the any-sense check in each additional fold.
Requiring exact alternative counts reduced the lead over literal to 59.50%
against 59.10%, with two wins in four folds. On first senses joint beat literal
in two of four folds. The evidence at this size supports finding words that
share **some** noun relationship. It leaves open which sense an occurrence
expressed.

## Can we rely on a choice that repeats?

Require the strict joint choice to hold on each of two disjoint halves of the
training documents. Fix the original questions throughout. This retained 34,168
comparisons (2.93%) over 2,278 target and fold combinations on small English,
against 156,715 (51.38%) over 1,186 targets on full Brown s0. Its any-sense
score was 61.77% against 59.04% literal and 60.80% shuffled. On s1–s4 this gave
59.96% against 59.41% literal. For first senses it lost to literal in all four
additional folds, 63.59% against 65.77%. The small result depends strongly on
what we count.

| Small English, any sense                          |               Observed | Reassigned labels |
| ------------------------------------------------- | ---------------------: | ----------------: |
| Every retained comparison                         | 21,154/34,168 (61.91%) |            50.01% |
| Equal weight per target within each fold          |                 31.30% |            23.33% |
| Each winning alternative once per target and fold |   1,629/9,598 (16.97%) |            12.31% |
| Greedy disjoint triples among gradable choices    |        61/321 (19.00%) |            18.62% |

Why the reversal? A related winner can beat many unrelated alternatives. An
unrelated winner can be graded only against the few related alternatives. The
average related winner accounted for 13 comparisons. The average unrelated
winner accounted for 1.6.

After seeing this result we [reassigned the grades](diagnostic.py) within
matched groups 39 times, keeping the number related to X fixed. The last column
is the mean across these [replays](diagnostic.tsv). Even with artificial labels
the score fell sharply when words could be used only once per sample. The
observed 19.00% falls inside the replay range of 14.37% to 22.25%. These are
checks on selection. The artificial labels can disagree across groups.

### Reserve the questions before checking relatedness

Our original [word-disjoint list](disjoint.tsv) took the first gradable choice
in a fixed order, using each word only once per sample and test across all
folds. We followed up by [reserving the words](reserve.py) before asking if the
question could be graded. Take the same order of folds, targets by hash and
unordered pairs by hash within each target. Keep only high confidence questions
among spellings with noun entries. Exclude all three from subsequent choices
even when neither alternative is related to X, or both are.

| Any sense     | Reserved | One related | Literal credit | Cartesian | Shuffled | Joint |
| ------------- | -------: | ----------: | -------------: | --------: | -------: | ----: |
| Small samples |      515 |          37 |           19.5 |        20 |       19 |    22 |
| Full Brown s0 |      530 |          16 |             11 |        12 |        9 |    11 |

Only eight small comparisons and two full Brown comparisons changed between
literal and joint. Only six small and three full Brown comparisons could be
graded using first senses. These [questions](reserved.tsv) avoid the earlier
dependence on the answer when selecting triples. They share training text and
the vocabulary can repeat across samples. We lack enough evidence to transfer a
proposed Meaning on agreement alone.

## What could we check on Voynich?

Require all three words to occur in withheld text. Match Y and Z on held count
band as well. Test a common held folio and a common immediate position missing
from both training rows. Treat the three names of the foldout as one group when
splitting the training text into halves. Folio labels for the shared location
test remain those of the transcription.

| Test                   | Comparisons | Literal |  Joint | Joint ties |
| ---------------------- | ----------: | ------: | -----: | ---------: |
| Main, same folio       |     107,989 |  53.29% | 50.62% |     89,752 |
| Main, fresh position   |      98,824 |  50.79% | 50.37% |     63,528 |
| Joined, same folio     |      77,888 |  53.01% | 50.51% |     66,904 |
| Joined, fresh position |      68,716 |  50.38% | 49.95% |     48,190 |

The joint comparison often lacks evidence to choose. The English versions of
these checks were weak too. For example, on small samples the joint scores for a
shared document and a fresh position were 50.11% and 51.10%. Neither test can
establish a common concept.

## Reproduce

Prepare [the text and WordNet inputs](../../similarity.md#reproduction). Run
from the repository root.

```sh
python3 -m unittest ai.training.voynich.construct.conditional.meaning.test_meaning
python3 -m ai.training.voynich.construct.conditional.meaning.grade
python3 -m ai.training.voynich.construct.conditional.meaning.diagnostic
python3 -m ai.training.voynich.construct.conditional.meaning.reserve
python3 -m ai.training.voynich.construct.conditional.meaning.extend
```

- In the fold scores, divide `credit_sum` by `targets` before averaging folds.
  For direct counts divide `right + ties/2` by `n`. Each control records strict
  gains and losses on switching to joint, then ties broken and ties introduced,
  split by the grade of the strict answer. Subsets `exact`, `agree` and
  `disjoint` respectively require identical counts, agreement across halves and
  greedy disjoint selection among gradable agreements.
- In the disjoint list, 1 favors the related word, −1 the other and 0 ties. In
  the reserved list 1 favors Y and −1 favors Z. Grade only unequal labels.
- In the diagnostic, draw zero is the original grading. For each draw average
  the five sample means for target scores. Pool the counts across samples for
  the other three ratios, then average the 39 reassigned draws.
