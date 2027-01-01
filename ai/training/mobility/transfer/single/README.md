# Can one word take another's positions?

A large fraction of observed positions in common gave a poor answer. On the same
640 held uses, choosing the word with the greatest coverage of immediate
positions produced **94 grammatical changes**. Restricting the choice to words
encountered about as often gave **554**. Of those, **115** worked where neither
new adjacency had been seen. There were 147 such attempts.

- [Overlap and shared count, all 154 cells](bands.md)
- [Retesting individual choices and the supplied examples on books](books-results.md)
- [What happened when we made several changes together](../compose/README.md)

## What is being compared?

In [Similarity from Symbols](../../../../symbols.md), a Position is where a
symbol **is**. Mobility is where it **can be**. We observe the former and test
inferences about the latter. Use a row of Brown as the collection. For a word A
at index i and another token at j record the origin token and the signed
displacement i − j. For `the dog ran` the immediate positions of `dog` include
`(the, +1)` and `(ran, −1)`. Deduplicate across occurrences.

- **All signed** keeps every other origin in the same row.
- **Immediate** keeps only ±1. A left and right neighbor can come from different
  sentences.
- **Together** keeps the ordered pair of immediate neighbors as a single entry,
  here `(the, ran)`. Both must occur together. There are no boundary markers in
  this test.

Let a and b be the number of entries for A and B, and c the number in common. To
replace A with B, choose one of the following maxima over all other alphabetic
training words, breaking ties by the lowest digest of B.

| Choice        | Score           | Eligible replacements                       |
| ------------- | --------------- | ------------------------------------------- |
| Directional   | c / a           | All                                         |
| Union         | c / (a + b − c) | All                                         |
| Count matched | c / a           | Between half and twice A's occurrence count |

A positive intersection is required. For fixed A, **maximizing c / a is
identical to maximizing c**. A word can cover most of A's positions by occurring
in a great many unrelated positions. For example, `the` covered 571 of `your`'s
705 immediate positions. Going back from `the` to `your`, the same 571 cover
just 3.6% of 15,763. Neither fraction tests what happens on a new sentence.
Union penalizes the unmatched positions in either row. The count restriction is
a separate comparison using raw token counts.

## One unseen use per word

The training rows contain 919,318 supplied tokens in 396 documents, including
777,217 alphabetic tokens of 36,119 kinds after case folding. Retain punctuation
as an origin. Score all ordered pairs before choosing any held position. For a
held internal source word in a 6–45 token sentence, a new frame means that the
proposed replacement has never occurred between the two immediate neighbors
together. Two new sides means that neither resulting ordered adjacency has been
witnessed at all. Choose the first eligible occurrence by digest. A proposal is
never changed to fit the sentence.

Brown development has 83,652 qualifying positions in 5,202 sentences, with
11,610 distinct source words, 9,746 present in training. Each
[planned check](plan.md) uses the **entire** inventory satisfying its
conditions. The first two numeric columns count distinct sources passing the
training rule and the number of those sources present in the held panel, before
requiring novelty.

| Directional choice                          | Trained | Present | New uses | Pass | Fail | Unclear | Both readers failed |
| ------------------------------------------- | ------: | ------: | -------: | ---: | ---: | ------: | ------------------: |
| All signed ≥95%, new frame                  |   1,171 |      87 |       80 |   12 |   67 |       1 |                  62 |
| Immediate ≥95%, ≥6 shared, new frame        |   2,079 |     623 |      570 |  170 |  398 |       2 |                 368 |
| Immediate ≥95%, two new sides               |  18,951 |   2,171 |      492 |  283 |  204 |       5 |                 186 |
| All signed ≥80%, ≥101 shared, two new sides |   4,515 |   2,444 |      838 |    6 |  831 |       1 |                 828 |

All four fail 95% even counting only objections shared by both readers. Some
checks selected the same construction. They use 79, 534, 452 and 753 distinct
source sentences respectively. The first spans 40 documents and the others each
span 52. Their distinct replacement counts are 25, 97, 220 and 4. In the last
check 829 of 838 choices were `the`. Omitting it leaves **zero of nine**
grammatical. In the second, dropping `and` raises 170/570 to 164/392. The
[full counts](first-results.tsv) include the range after dropping one document
at a time. These statements are exact for the designated uses under the rubric.

## Same word in the same sentence

The [comparison](comparison.md) required at least 20 training occurrences and a
proposal from all nine methods. From 3,591 eligible sources take 640 without
replacement, one use per source, in 591 sentences and 52 documents. The control
chooses an arbitrary other word in the same occurrence band. The first
occurrence by digest stays fixed regardless of novelty. Each cell in the last
two columns shows passes over attempts. The subsets in those columns depend on
the choice.

| Positions and choice      | Pass / 640 | Fail | Unclear | New frame | Two new sides |
| ------------------------- | ---------: | ---: | ------: | --------: | ------------: |
| Frequency control         |        333 |  306 |       1 |   323/628 |       141/344 |
| All signed, directional   |         62 |  578 |       0 |    47/612 |         0/125 |
| All signed, union         |        463 |  175 |       2 |   435/611 |       133/227 |
| All signed, count matched |        414 |  225 |       1 |   389/614 |       117/232 |
| Immediate, directional    |         94 |  543 |       3 |    75/592 |          3/24 |
| Immediate, union          |        543 |   97 |       0 |   492/586 |       149/186 |
| Immediate, count matched  |    **554** |   86 |       0 |   506/590 |       115/147 |
| Together, directional     |        497 |  142 |       1 |   387/517 |         59/83 |
| Together, union           |        527 |  112 |       1 |   479/590 |       205/273 |
| Together, count matched   |        538 |  102 |       0 |   472/571 |       150/197 |

For example, substituting `brilliant` for `rigid` produced “Can they stand
brilliant scrutiny?” Both `stand brilliant` and `brilliant scrutiny` were new to
the training set. Both readers accepted the result. In all 640 questions the
immediate count restriction gained 238 grammatical answers over the frequency
control and lost 17. Relative to unrestricted immediate coverage it gained 471
and lost 11. Among the 552 uses with a new frame for both choices it gained 413
and lost nine. See the [paired changes](pairs-changes.tsv) and
[method counts](pairs-results.tsv). These differences are descriptive. The data
do not settle small differences among the leading procedures.

The absolute 95% test required **46 definite failures** per method. The least
among the nine was 86, including 74 unanimous. The exact hypergeometric test has
99.746% power at a 10% definite failure rate, using a 5% family allowance across
all nine. The sampling model treats the frozen digest order as a uniform
permutation of the fixed inventory. It does not model other English documents,
shared reader errors or a new set of word pairs.

## Does a high score predict the better direction?

For each highest immediate directional choice with at least six shared
positions, at least 90% coverage forward and at most 50% in reverse, find a new
frame in each direction. Of 1,101 pairs with both words present, 1,022 had both
uses. They produced **116** successes both ways, **146** forward alone, **143**
reverse alone and **617** neither. Two forward uses were unclear. We count only
accepted answers as successes.

A single frequent B can participate in hundreds of questions. These 1,022 pairs
used 112 distinct B words and only 115 reverse slots. Taking one pair per B
gives 68/112 forward and 65/112 reverse. Removing the most frequent B instead
gives 247/629 and 180/629. The uses differ across directions and the comparison
is sensitive to weighting. This [census](reverse.tsv) supplies no general
license to choose a direction from the larger percentage alone.

## Review and reproduction

Two independent GPT-6.2 Sol readers at high effort read each distinct display
with the proposed token marked. They saw the full text, without the original
answer or the rule. The [rubric](rubric.md) accepts grammatical nonsense.
Readers can encounter related variants in a packet. They use the same model
family and can share biases. A lead reviewer independently judged each split
with the original answers and votes withheld. Joint uncertainty stays uncertain.
In the first census the readers split on 86/2,056 displays, including the hidden
controls. The unchanged controls received 119 passes and one uncertain. In the
comparisons the new ballots split on 484/7,349. The [grid](bands.md) and
[books](books-results.md) report their own reviews.

Each manifest identifies the source document, zero-based row and token,
proposal, position counts, novelty and digest. In the novelty column, `seen`
means a witnessed frame, `0` two individually familiar sides, and `1` or `2` the
number of new sides. The control without a position map has zeroes for its
position counts. Look up the digest in the corresponding `*-votes.tsv` or an
earlier stage for a reused display. Those files record both votes and the final
label. All proposed changes are alternatives, with no exact copies or
abstentions within an eligible inventory. Cases outside an inventory are
excluded, never counted as failures.

After [preparing Brown and PG-19](../../../corpus/README.md), run these commands
from the repository root. The saved votes suffice for replay. The separate
`review` module imports fresh ballots only when repeating the human-readable
review procedure.

```sh
m=ai.training.mobility.transfer.single
folder=ai/training/mobility/transfer/single
work=tmp/mobility-transfer
python3 -m "$m.encode"
g++ -O3 -std=c++20 -Wall -Wextra -pedantic "$folder/rank.cpp" -o "$work/rank"
"$work/rank" "$work"
python3 -m "$m.first"
python3 -m "$m.outcomes"
python3 -m "$m.compare"
python3 -m "$m.outcomes" pairs
python3 -m "$m.grid"
python3 -m "$m.grid" score
python3 -m "$m.remaining"
python3 -m "$m.remaining" score
python3 -m "$m.audit"
python3 -m unittest "$m.test_transfer"
```

The [independent audit](audit.py) reconstructs selections and all 22,058 scored
intersections in the first, paired and grid manifests directly from the supplied
Brown rows. It also checks the 640 arbitrary controls, and independently reranks
36 combinations of source and representation across the entire vocabulary,
including tied maxima and 291 cell representatives.
