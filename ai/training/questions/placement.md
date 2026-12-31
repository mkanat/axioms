# Where should the moved word return?

Consider
[Is the mayonnaise too sour?](https://tatoeba.org/en/sentences/show/13670792)
(mervert1, [Tatoeba](https://tatoeba.org/),
[CC BY 2.0 FR](https://creativecommons.org/licenses/by/2.0/fr/)). The early
procedure put `is` after `the`. That means separating `the` from `mayonnaise`,
even though +1 is their strongest observed position in that direction.

Use the [multi-sentence matrix](../../symbols.md#a-multi-sentence-matrix) of B
relative to A. Let $C_d(A,B)$ count the occurrences of B exactly $d$ words after
A. Define

$$
s(A,B)=\frac{C_1(A,B)}{\max_{d>0}C_d(A,B)}.
$$

Use zero when there is no evidence. This is the strength of the +1 column
relative to the largest column in that direction for the same ordered pair. One
isolated witness can give full support. This measure is an experimental
extension of the paper.

Putting H between A and B **creates two adjacencies and removes one**. Choose
the position with the largest $s(A,H)+s(H,B)-s(A,B)$. Break ties by the fraction
of uses of B that follow a frequent mover, then by earliest position. Use zero
for that fraction if B follows a frequent mover fewer than three times. In
[positions.py](positions.py) the source sentences are scanned only for pairs
needed by the inputs. Each position counted is from training. Repeated Masses in
the same row have distinct positions.

| Separate           | A before `is` | `is` before B | Lost A before B | Difference |
| ------------------ | ------------: | ------------: | --------------: | ---------: |
| the ... mayonnaise |       1/11445 |           0/2 |             4/4 |     −1.000 |
| mayonnaise ... too |           4/4 |     1185/1185 |               0 |  **2.000** |
| too ... sour       |          2/21 |           8/8 |             6/6 |      0.095 |

This returns **The mayonnaise is too sour.** The entries in the first row also
explain why a single witness of `the is` counts for so little. Separating the
middle pair works even though we have never seen that ordered pair at any
positive distance in these training statements.

## Test on previously unused groups

We explored several position rules on the previous panels. For example on the
[96 controlled questions](series.tsv), counting only the two gains gave 51 exact
statements. Counting only the lost adjacency gave 73. Both together gave 78.
These results informed the [plan for a fresh blind sample](position-plan.md).

The fresh sample used questions starting with a known mover, excluding the
simple insertion word and the two heads associated with spelling changes. The
next word had no observed standalone exchange with two different movers. This
targets uncertain return positions. It does not ask whether the method can
distinguish all kinds of question. We selected 240 from 403 available. Both
writers gave the same answer on 224 and both declined ten. Every rule here wrote
a statement on every request.

| Evidence for return position                          | Exact / 224 |
| ----------------------------------------------------- | ----------: |
| Original position rule                                |         145 |
| Most often following a mover, as a fraction of uses   |         155 |
| Also check the two ends of the preceding Collection   |         168 |
| Raw +1 counts in the three terms                      |         152 |
| Presence or absence at +1                             |         182 |
| Count only what is lost                               |         172 |
| Count only what is gained                             |         187 |
| Pool both directions by distance                      |         171 |
| Use +1 relative to the peak across both directions    |         194 |
| **Use +1 relative to the peak in the same direction** |     **195** |

The last rule gained 52 answers and lost two against the original procedure.
Against gains alone, it gained ten and lost two. Against the other signed peak
rule it gained three and lost two. The data separate the signed and unsigned
rules more clearly than the two ways of computing a peak.

Of 157 agreed questions absent as stretches and more than one edit from any
training row, 143 returned exactly. CK's rows account for 46/59 and the
remainder 149/165 across all agreed questions. Judged against the two writers
separately the rule matched 195/229 and 196/230. These figures measure exact
responses to a request, with all the limitations of
[the writing instructions](guidelines.txt).

The plan intended to isolate placement. A post-hoc [audit](audit.py) enumerated
every permissible return position and compared each with the saved reference
digest. Only **198 of the 224** references could be reached by moving one word.
Fourteen had just one possible position. Among the 184 reachable references with
a choice, the earlier rule got 131, using the right-hand fraction alone 141,
unsigned positions 157, and the new rule 181. The 26 unreachable responses
needed other changes. In the private review text, 22 involved replacing `any` or
a longer word beginning with it by `some` or its counterpart. These counts
explain the misses. The fixed test score remains 195/224.

## Joined words, tested independently

Reusing a position before the same following word had sometimes expanded a
joined ending incorrectly. Prefer the observed moving words **ending in the same
letters** as the text after the apostrophe. Among them, first prefer any with a
witness at this same following word. Then take the most frequent in all the
aligned statements. The earlier rule is the fallback. This guards against, for
instance, choosing `was` for `'m` merely because `was` is common in that
location.

In the [preceding panel](nested.md) the disagreement screen had biased the
joined-word selection. The new draw uses a separate ID ordering **after** the
last statement in the disagreement sample, excluding prior groups. Among 13,393
available statements with a recognized first-word ending outside the nested
screen, 240 were selected. Of these, 227 had agreeing answers and 12 were
declined by both. All procedures offered a question on all rows.

| Rule                                                    | Exact / 227 |
| ------------------------------------------------------- | ----------: |
| Direct alignments only                                  |         186 |
| Also align statements                                   |         189 |
| Require matching letters, then choose the most frequent |         205 |
| Also prefer support at the following word               |     **209** |

The last rule gained 20 and lost none relative to the second. CK wrote 98 of
these 227 inputs, with 97 exact results. Other contributors account for 112/129.
Among the 123 inputs absent as stretches and more than a one-word edit from
training, 107 matched. The ending `'s` can belong to a name expressing
possession, so moving it is sometimes a mistake even when the letters agree.

The [full scores](fresh-scores.tsv) give both directions separately. `peak`
refers to the position rule on questions. In the raw prediction file every
matrix column on statements simply retains `letters`.

## Moving from utterances to books

The [scale plan](scale-plan.md) asks how dependent the result is on the
collection supplying the position counts. Keep the discovered movers and tie
criterion from Tatoeba. Replace the matrix with observations from increasing
amounts of [PG-19 training text](../corpus/README.md).

The 224 previously judged Tatoeba questions stay fixed. In a second test we know
a word's former position because **we displaced it ourselves**. First drop the
41 PG-19 test books with substantial [passage overlap](../corpus/overlap.md).
From the remaining 59, split paragraphs on standalone periods, exclamation marks
and question marks. Among 37,469 eligible period-ended stretches, 36,930 were
distinct and 15,352 had exactly one known mover in an interior position after
excluding the three types above. Move it to the front and ask where it came
from. Some resulting arrangements would be poor English questions. These are
tests of placement alone.

Exclude a case if **any** candidate return of the word would give a complete
eligible training statement from either source. This removes 915 items, leaving
**14,437** across all 59 books. This filter uses the full data even for the
smallest position tables. Shorter sequences can still repeat. The Tatoeba column
below uses all 224 questions. The [complete table](scale.tsv) also gives the 208
remaining after applying that filter to these questions.

| Position evidence      | Eligible statements | Tatoeba / 224 | Books / 14,437 | Mean across 59 books | Crossed more than one word / 9,198 |
| ---------------------- | ------------------: | ------------: | -------------: | -------------------: | ---------------------------------: |
| Original Tatoeba       |           1,247,249 |           195 |         11,001 |                75.7% |                              6,689 |
| 1,031,750 PG-19 tokens |               5,447 |           148 |          9,657 |                67.4% |                              5,443 |
| 10,138,740             |              67,977 |           173 |         10,890 |                76.2% |                              6,438 |
| 100,039,482            |             702,657 |           185 |         11,772 |                82.3% |                              7,185 |
| 1,000,041,002          |           6,936,625 |           189 |         12,397 |                85.4% |                              7,645 |
| 2,379,580,332          |          16,580,979 |           190 |     **12,552** |            **86.5%** |                          **7,755** |

PG-19 sizes count all tokens before selecting eligible statements, and include
the entire book reaching each threshold. We count repeated occurrences in PG-19.
The smaller Tatoeba table uses the original deduplication. The different sources
also have very different styles, content and rates of eligible statements.

- **More examples help when using the shape of the position counts.** With the
  full PG-19 matrix the primary rule recovered 86.9% of displaced words. It
  outperformed the one-million-token version in 57 books and tied in two. Going
  from one billion to the whole source helped 34, tied 14 and hurt 11. The extra
  text was less valuable on the Tatoeba questions, where even the complete book
  collection fell short of the smaller in-domain matrix.
- **Simple presence can become less discriminating.** The adjacency presence
  control reached 9,356/14,437 with ten million tokens. With all the text it got
  8,558. Using raw counts got 8,957. The peak rule beat both controls in all 59
  books.
- **The lost adjacency still matters.** At full size counting only the gains
  gave 11,558. Charging for the loss improved 1,510 results while spoiling 516,
  and helped 53 books, tied four and hurt two. Using the lost adjacency alone
  gave 9,244.
- **Direction matters more than the precise normalizer.** Ignoring direction
  produced 10,954. Retaining the signed numerator and allowing either sign for
  the denominator gave 12,710, slightly above the original 12,552. With equal
  weight per book, the two averages were 86.6% and 86.5%. The alternative helped
  29 books, tied nine and hurt 21.

The [book comparisons](scale-paired.tsv) use the full-data positive-peak rule as
reference. Each row gives the changes for the same test items. Neither the
increasing samples nor the books are independent replications of all English.
This is a controlled test of restoring the position of one known word. It says
nothing by itself about the likelihood that a speaker would form the displaced
question.

## Can a mover borrow the positions of its peers?

In a second complete scan we counted all 30 movable Masses eligible for
displacement as possible origins for the two new adjacencies. We kept the exact
old pair when computing the loss. This tests alignment by earlier Mobility in
place of an exact Mass. The second scan reproduced the original columns and
every individual success flag.

| PG-19 position evidence | Use the actual Mass | Pool all movers | Pool only for absent pairs | Earliest tie with actual Mass |
| ----------------------- | ------------------: | --------------: | -------------------------: | ----------------------------: |
| 1 million               |               9,657 |           8,842 |                      9,295 |                         9,249 |
| 10 million              |              10,890 |          10,004 |                     10,663 |                        10,828 |
| 100 million             |              11,772 |          11,109 |                     11,683 |                        11,755 |
| 1 billion               |              12,397 |          11,770 |                     12,357 |                        12,375 |
| Full                    |              12,552 |          11,952 |                     12,526 |                        12,535 |

All columns use the same 14,437 cases. Pooling all movers cost 600 at full size.
Using their positions on a side only when that ordered pair was absent at every
positive offset cost 26. That small difference reversed when weighting books
equally, with fallback ahead by 0.20 percentage points. On the 224 Tatoeba
questions, pooling improved the smallest PG-19 sample from 148 to 156 but fell
from 190 to 186 on the full sample. Sharing the movement across an opening does
not imply the same preferences for the neighboring words.

The final column removes the Tatoeba tie criterion. At full size the position
evidence gives nearly the same results without it. The complete scale run took
about 8½ minutes here and used under 400 MiB of RAM.
`python3 -m ai.training.questions.scale --summarize` rebuilds the two summary
files from local per-row results.
