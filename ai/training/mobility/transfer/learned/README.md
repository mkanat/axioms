# Discovering substitutions and using them in new places

From 100 million PG-19 tokens, the program chose **606 pairs**. On one
previously unseen use per direction, 1,148 of 1,212 changes were grammatical
(94.72%). With a new use in each eligible book, it was 1,751 of 1,929 (90.77%).
The second question gives common words more opportunities to matter.

[Checking the particular position](local.md) ·
[Making three changes together](../compose/books/README.md) ·
[Selection and scoring plan](plan.md)

## How the words were chosen

Observe each occurrence of a lowercase alphabetic token between two supplied
tokens in a training paragraph. Keep the set of distinct ordered pairs of those
neighbors. Compare A and B by the size of the intersection divided by the size
of the union. Each must choose the other as its **unique** best choice, with at
least 100 shared pairs and a score of at least 0.10. Every other observed
lowercase word competes, including those with too little evidence to pass the
final cut. Punctuation and case are preserved.

We chose these cutoffs after seeing
[where the three supplied pairs ranked](../scale/examples.md). At 100M, `jumped`
had 1,011 frames and `leaped` had 969. Their intersection contained 194. Their
union contained 1,786. The resulting score, about 0.109, outranked every other
option for each of them. The same procedure also paired `dog` with `horse`, and
`wall` with `walls`. It found neither `dog ↔ cat` nor `fence ↔ wall`. Selecting
similar positions can overlook number, verb form or a second use of the same
word.

No new sentence is involved in selecting B. After learning the pairs, look for
actual uses of A in a further 2,000 books. Require a word or punctuation mark on
each side. At least one resulting ordered adjacency with B must have **never**
appeared in training. Select a use by digest, without changing the proposed B.
For the stricter check require both adjacencies to be new. A held appearance of
A licenses the question, never its answer.

## What did the larger corpus buy?

Among 2,641,110 held paragraphs, 455,651 met the length, capitalization,
terminal punctuation and duplication tests. They contained 6,542,361 internal
lowercase alphabetic positions. The columns below count eligible positions
before assigning one question per direction or book.

| Prefix | Reciprocal pairs | Mapped positions | At least one new side | Two new sides |
| ------ | ---------------: | ---------------: | --------------------: | ------------: |
| 1M     |                1 |           56,315 |                21,242 |         2,089 |
| 10M    |               59 |          471,918 |               103,843 |         8,471 |
| 100M   |              606 |        1,365,692 |               203,791 |        11,588 |

The program found many more pairs with substantial shared evidence. At 100M the
rule supplied a replacement at 20.87% of the internal positions. Only 3.11% of
all positions could test transfer to a new side. These
[coverage counts](coverage.tsv) describe what could be tested. We scored the
following complete inventories of designated uses.

| One use per                 | Prefix | Pass / attempts | Failed | Unclear | Both failed | Different books |
| --------------------------- | -----: | --------------: | -----: | ------: | ----------: | --------------: |
| Source word                 |     1M |             2/2 |      0 |       0 |           0 |               2 |
| Source word                 |    10M |         109/118 |      9 |       0 |           8 |             112 |
| Source word                 |   100M | **1,148/1,212** |     58 |       6 |          51 |             684 |
| Source word, both sides new |   100M | **1,031/1,122** |     73 |      18 |          61 |             636 |
| Book                        |   100M | **1,751/1,929** |    143 |      35 |         123 |           1,929 |

All rows are changes. There are zero exact copies and no abstentions after
eligibility. Of the 1,212 directions, 90 had no two-new-side use. Of 2,000
books, 71 had no qualifying use at 100M. The 100M source-word result falls
between 94.72% and 95.21% depending on six uncertain items. **We cannot decide
95% for that inventory.** Both stricter novelty and book weighting failed the
95% benchmark even counting only failures shared by both readers.

The [paired counts](pairs.tsv) show both directions worked on 549 of the 606
pairs. Fifty worked in one direction and seven in neither. These are two
designated contexts. They cannot tell us whether any individual pair works in
most of its possible uses. Removing all pairs from the earlier
[Brown-to-books work](../single/book-maps.tsv), including the supplied examples,
leaves 1,126/1,186 grammatical in the source-word census, 1,009/1,096 with two
new sides and 1,501/1,662 on the book questions.

From 10M to 100M, 93 sources remained in both maps and 80 retained the same
proposed replacement. The 1,119 newly covered sources added 1,063 grammatical
outputs on their designated uses. Of 25 lost sources, 22 had a grammatical
change in the smaller study. Only 46 cases used the exact same source position
at both sizes. In just **seven** of those did the outputs differ. None of those
seven changed the pass decision. The [comparison](changes.tsv) lacks power for a
small gain in quality on the same questions. It establishes a large change in
the reach of the rule.

## What can we conclude from this many observations?

We reviewed every designated use. Counts are exact for the stated inventories,
subject to the judgments. The 4,383 questions gave 3,790 distinct marked
paragraphs. Each went to two independent GPT-6.2 Sol readers at high effort,
with no original answer or method shown. The [rubric](../single/rubric.md) tests
grammar alone. Including 150 hidden unchanged controls, 91 of 3,940 displays
received different votes. The lead reviewed those from the text alone. The
controls had 147 passes, one failure and two unclear outcomes. Repeated title
editions, foreign passages, catalog entries, defective source text and
systematic reader errors all limit generalization. See the
[results](results.tsv) for leave-one-book-out ranges. When a few doubtful
readings could change a conclusion, we say so.

## Replay

Use [the prepared PG-19 corpus](../../../corpus/README.md) and the
[saved reciprocal choices](../scale/examples.md). The first command rebuilds
[the questions](questions.tsv). The next uses the saved
[blind decisions](learned-votes.tsv). The [independent audit](audit.py) checks
the training prefixes, held book hashes, all pair counts and each designation
directly from the supplied text. The last commands reproduce the
[position check](local.md) and its fresh comparisons. All indexes are zero-based
within the specified book. Run from the repository root.

```sh
m=ai.training.mobility.transfer.learned
python3 -m "$m.place"
python3 -m "$m.score"
python3 -m "$m.audit"
python3 -m "$m.local" prepare
python3 -m "$m.local"
python3 -m "$m.matched"
python3 -m "$m.compare" matched
python3 -m "$m.matched" extension
python3 -m "$m.compare" extension
python3 -m "$m.compare" pooled
python3 -m "$m.triples"
python3 -m "$m.search"
python3 -m "$m.compare" search
python3 -m unittest "$m.test_learned"
```
