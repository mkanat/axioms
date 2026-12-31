# Which form did the book use?

In the editorial notices for PG-19 book pg31195 we find

> 'Nonchalance' changed from 'Nonchalence'.

The first spelling appears twice outside the identified notes, the second never.
Now consider the same arrangement of two quoted spellings with the words
`changed to` between them. Can observations of **other** books tell us which
member of that pair we would find elsewhere in the book? This lets us test the
[change of conclusion](../README.md) with a document as the unit of observation,
using notices we did not write.

The best whole-phrase comparison recovered the occupied side with **6,858.5
credits out of 7,144**, compared with 6,447 from general spelling frequency and
5,287 from choosing the later word. The task supplies both options. For a test
with the second option still missing, see
[completing the actual notice](open/README.md).

## Split and construction

Use only the [28,600 PG-19 training books](../../../corpus/README.md). The first
14,300 books in prepared order supply the evidence, the next 14,300 supply these
questions. Other experiments in this repository have seen both sets. We explored
the first 3,000, then recorded a [plan](plan.md) and [digests](before.sha256)
before running the comparison in the second half.

[collect.py](collect.py) searches the first and last 75 paragraphs for
`transcrib` or `errata` ignoring case. We mark 75 paragraphs starting at each
hit. In any of these paragraphs, take two separately quoted, different,
alphabetic words with one to six intervening tokens containing no quote. Keep
exact case, punctuation and positions. Detecting these notes uses a supplied
search cue. We give the reader no list of words that indicate a replacement, or
which way it goes.

The observation is which spelling occurs anywhere in the book **outside** the
marked paragraphs. No assumption about the correct edition is needed. The totals
include multiple observations of a form in different notices.

| Books          | First only | Second only |  Both | Neither |
| -------------- | ---------: | ----------: | ----: | ------: |
| Earlier 14,300 |      1,461 |       5,282 | 2,653 |     540 |
| Later 14,300   |      1,973 |       6,450 | 2,840 |     530 |

Keep the one-sided observations. In the earlier half, the two forms are
alternative origins and the intervening phrase is a Collection in the sense of
[Similarity from Symbols](../../../../symbols.md). Count each earlier book once
per phrase and occupied side. A book can support both sides. The incoming phrase
alone is visible to the position comparisons in [run.py](run.py). The two
spelling forms enter a separate [frequency control](frequency.py) using
1,160,760,653 tokens outside the earlier note blocks.

- **Whole** takes the books supporting each side with exactly that intervening
  phrase. Choose the side with more supporting books.
- **Signed** counts the books supporting each word in the phrase at its
  positions relative to each quoted word. Sum across positions. **Unordered**
  counts each different word regardless of position.
- **Closest** first aligns each earlier phrase sharing at least one token with
  the current phrase. Prefer the most identical signed positions, then the
  largest number of shared tokens in order, then the least length difference.
  Pool books supporting the tied best phrases, once per book and side.

A tie, including no support, earns half. For the distinct sample we remove every
pair of spellings seen in a notice on either side in the earlier half, including
observations of both or neither and pairs in the opposite order. Of the 8,423
one-sided questions, 1,086 thus drop out. Keep the first remaining occurrence of
each ordered pair with each exact phrase.

## The direction of the change

| Choice                 | All 8,423 | Distinct 7,144 | Mean over 1,270 distinct-sample books |
| ---------------------- | --------: | -------------: | ------------------------------------: |
| First                  |     1,973 |          1,857 |                                21.17% |
| Second                 |     6,450 |          5,287 |                                78.83% |
| More frequent spelling |   7,649.5 |          6,447 |                                86.46% |
| Whole                  |     7,619 |          6,396 |                                88.43% |
| Signed                 |   7,942.5 |        6,723.5 |                                88.52% |
| Unordered              |   7,946.5 |          6,730 |                                88.57% |
| Closest                | **8,101** |    **6,858.5** |                            **90.86%** |

Closest had 6,819 unique correct readings, 246 wrong and 79 ties in the distinct
sample. The lower score from giving each book equal weight matters. A single
long list of very similar editorial changes can supply many questions.

- With `changed to`, seven earlier books supported the first side and 551 the
  second. Picking the second got 2,582/2,591 in 513 later books.
- With `changed from`, just two earlier books supported the first side. Whole
  and closest got 65/65, all first. Signed words and unordered words got
  **zero**. The correct earlier phrase makes a difference here. There were only
  four later books in that comparison.
- Among 1,241 observations with **previously unsupported phrases**, choosing the
  first word got 1,091, closest got 1,083 and unordered got 1,095. There is
  little evidence here for transferring the direction to novel wordings. The
  first-side skew also calls for checking what the extraction was finding.
- For 162 cases with both words observed at least 50 times in the earlier books
  and neither more than twice as frequent, closest got 143, frequency 91. When
  neither spelling was seen, closest got 275/291.

## What was the notice saying?

The procedure can join unrelated pairs. In pg42701 the paragraph numbered 1908
from zero has `'Roberth' to 'Robert' Chapter VI, Sec. 36 'browbreat' to`. It
extracted `Robert` and `browbreat` as if the chapter and section were a phrase
relating them. We therefore followed up after seeing results.

[isolated.py](isolated.py) retained only paragraphs with one eligible pair. On
3,013 distinct examples in 865 books, closest had 2,897.5, the second word 2,719
and general frequency 2,704.5. Requiring also that every intervening token be
alphabetic left 2,934 questions. Under these restrictions `changed from` gave
only two examples in one title. `amended from` still gave 120 from 31 books, all
first, and closest predicted all 120.

We also made a [separate plan](review.md) and [recorded](review.sha256) the
[program](review.py), [instructions](reader.md) and blind displays for checking
whether either position was intended as the replacement. This time we kept
alphabetic phrases even when the paragraph contained other pairs. We included
cases where both or neither spelling appeared elsewhere. Within each of four
occupancy patterns and three outcomes of the Whole method, take up to 48
distinct cases by digest. Show up to 22 tokens on each side. Two independent
agents each read every item with no access to these groups, predictions or the
rest of the book. The [judgments](grades.tsv) are from 16 agent sessions in one
model family.

Of 552 excerpts from 401 books, both readers identified the first word as the
intended replacement on 54 and the second on 191. Both judged 289 to lack that
relation and left 12 uncertain. Six judgments differed. **The counts are
specific to the stratified sample.** Cases where a frequent expression
identified the second position were strongly undersampled.

| Agreed corrections             | Count | Second | Frequency | Whole | Closest |
| ------------------------------ | ----: | -----: | --------: | ----: | ------: |
| All                            |   245 |    191 |     177.5 |   218 |   225.5 |
| Only one spelling elsewhere    |   143 |     98 |     114.5 | 118.5 |   125.5 |
| Both or neither elsewhere      |   102 |     93 |        63 |  99.5 |     100 |
| Phrase without earlier support |    36 |     26 |        26 |    18 |    25.5 |

The last row overlaps the two previous rows. On 23 of the 143 with one observed
spelling elsewhere, the intended change pointed the other way. In pg57237 the
note changes `the` to `them`. Outside marked blocks we counted three `the` and
zero `them`. A search anywhere in a book might find unrelated uses, exclude a
relevant passage in the 75-paragraph block, or miss an inflection or change of
case. Thus the observed spelling is an imperfect clue to the editor's intention.
Shared wording still transferred a useful direction to 100 of the 102 cases with
no unique observed answer.

## Open continuation

[The open experiment](open/README.md) cuts before the second spelling. It uses
the earlier books and the exposed part of the current book. Among 9,776 openings
with strong evidence for a direction, the combined comparison recovered 6,773
next tokens, compared with 6,658 using spelling and frequency with the same
book. Over all 29,151 openings that simpler method won, 7,281 to 7,074. Of 8,225
longer endings containing two distinct alphabetic words, 61 were exactly
recovered. Sixty were new combinations. See the linked study for the
earlier-text checks, examples, remaining failures and an exploratory improvement
using the order of passages within a book.

## Reproduce

Prepare [PG-19](../../../corpus/README.md) and keep the book parts. Run from the
repository root. The digests include the generated learning rows and anonymous
displays.

```bash
python3 -m ai.training.parallel.revision.errata.collect learn
python3 -m ai.training.parallel.revision.errata.frequency
sha256sum --quiet -c ai/training/parallel/revision/errata/before.sha256
python3 -m ai.training.parallel.revision.errata.collect check
python3 -m ai.training.parallel.revision.errata.run
python3 -m ai.training.parallel.revision.errata.isolated
python3 -m ai.training.parallel.revision.errata.review make
sha256sum --quiet -c ai/training/parallel/revision/errata/review.sha256
python3 -m ai.training.parallel.revision.errata.review
python3 -m unittest ai.training.parallel.revision.errata.test_books
```
