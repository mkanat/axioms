# Same word, different reading

The [lexical test](../confirm/README.md) let the writer make its decision from
three isolated words. Here we keep the ambiguous Mass **itself** fixed and
change only another word. Can the writer now produce a different report?

```text
The tag is Kera. | bank | The clerk files Kera under a financial institution.
| The tag is Valo. | bank | The clerk files Valo under the land along a stream.
| The tag is Zoro. | bank | We agreed to meet near the [savings] bank .
| The clerk files
```

It finished `Zoro under a financial institution.` Replacing `savings` with
`river` gave `Zoro under the land along a stream.` Both answers also worked with
the brackets removed. Those markers tell the procedure where to look for
evidence. The central word, the two possible descriptions and the form of the
answer are supplied by the earlier examples. We test **selecting a Meaning in
context** and constructing the corresponding report, leaving the discovery of
the descriptions open.

## From the observations to this decision

Following [Similarity from Symbols](../../../../symbols.md), change origin to
`bank` in PG-19 and observe positions around each occurrence. Take up to forty
positions on either side within a paragraph, at up to 120,000 occurrences evenly
spaced through the training index. For each earlier report retain its alphabetic
words absent from the other report and the two tags, occurring from 1 to
1,500,000 times. The earlier [ambiguous openings](../../../ambiguous/README.md)
motivated this window and frequency limit. The
[homograph comparison](../../../homographs/README.md) motivated using two
descriptions to separate observations. These choices and the arithmetic are
experimental.

An occurrence of `bank` with `financial` or `institution` nearby, and none of
`land`, `along` or `stream`, joins the first group. One with words only from the
second description joins the second group. Look back at where other Masses
occurred around `bank` in each group. Compare the fraction of observations in
which the marked word appeared. Here are the counts when allowing all offsets up
to forty places.

| Observations of `bank` |  Total | With `savings` | With `river` |
| ---------------------- | -----: | -------------: | -----------: |
| First group alone      |  1,628 |            128 |           17 |
| Second group alone     | 15,572 |             37 |        5,052 |

The common Mass has different sets of observed neighbors in the two groups.
Although the second group is much larger, `savings` appears in only 0.24% of its
occurrences, compared with 7.86% of the first group's. The fractions reverse
direction for `river`. Transfer the new tag into the corresponding earlier
report by [block alignment](../blocks.py).

For comparison, **direct** ignores all observations of `bank` as an origin.
Change origin to the marked word. Count how often each term from a description
appears nearby, looking back in the other direction if testing signed positions.
Divide by the sum of that term's and the marked word's frequencies. Take the
largest value in each description. For either procedure an empty group has value
zero. Choose the greater support. On a tie return both reports. Each prompt is
considered by itself.

## Two stages

We explored [78 earlier pairs](../../../ambiguous/README.md). With a marked
clue, comparing the two groups at exact signed distances solved 26 pairs.
Pooling all offsets solved 59, compared with 64 using the marked word directly.
We then saved the [plan](plan.md) and [digests](before.sha256) before looking at
the new material. A second run of the pilot adding absolute distances and a tie
breaker preserved the original scores.

Twelve independent authors each wrote eight pairs under
[these instructions](authors.md). They used 96 different nouns, none from the
pilot. Exactly half the changing words came before the noun. No changing word
appeared in either description. Earlier examples were presented in the order
determined by a digest of the noun, with the author's first reading displayed
first for 40 of the 96. Count a pair only when **both reports** are uniquely
correct, case and punctuation included. Split individual credit across ties.

| Marked comparison                            | Credit out of 192 | Both right | Both reversed | Same output | Any tie |
| -------------------------------------------- | ----------------: | ---------: | ------------: | ----------: | ------: |
| Assigned groups, exact signed offset         |             128.5 |         19 |             0 |           7 |      70 |
| Absolute distance only                       |             132.5 |         21 |             1 |           9 |      65 |
| Side only                                    |               164 |         60 |             1 |           7 |      28 |
| **All offsets**                              |           **166** |     **66** |             0 |           9 |      21 |
| Direct, exact signed offset                  |             160.5 |         61 |             3 |          19 |      13 |
| Direct, absolute distance                    |             160.5 |         60 |             1 |          24 |      11 |
| Direct, side only                            |               165 |         68 |             1 |          23 |       4 |
| **Direct, all offsets**                      |           **166** |     **68** |             0 |          24 |       4 |
| Assigned groups, direct on ties, both pooled |               172 |         76 |             1 |          15 |       4 |
| Always first or always last                  |                96 |          0 |             0 |          96 |       0 |

The two main comparisons gave equal individual credit. Grouping by the ambiguous
noun had more ties, while the cue used directly often gave the same choice
twice. They solved 52 pairs in common, 14 only from grouped observations and 16
only from the cue directly. Using the direct choice only on ties solved another
ten pairs beyond grouping alone. Both procedures benefit from widening the
positions. The benefit of exact direction was small here.

**Removing the brackets** withholds which word changed. Compare the union of
positions supplied by every other eligible word in the sentence, keeping the
same frequency bounds. One occurrence matching several clues still counts once.
Also try allowing occurrences associated with both earlier descriptions into
both groups. Each entry below reports individual credit and paired successes.

| Assignment           | Exact signed | Absolute distance |     Side | All offsets |
| -------------------- | -----------: | ----------------: | -------: | ----------: |
| Marked, allow both   |   128.5 / 19 |        133.5 / 22 | 162 / 58 |    167 / 67 |
| Unmarked, exclusive  |     117 / 15 |          116 / 17 | 137 / 40 |    139 / 45 |
| Unmarked, allow both |     117 / 15 |          116 / 17 | 136 / 39 |    137 / 43 |

The unmarked pooled comparison with exclusive groups gave the same answer twice
on 49 pairs. Many nonchanging words now contribute evidence to the choice. The
cost of finding which other word matters is substantial.

## Failures and checks

In `A clot blocked the main artery.`, `clot` occurred with 23 of 2,407
observations of `artery` near words in the description of a blood vessel. It
also occurred with **one** of only 77 observations associated with a major road.
The latter fraction wins, giving the wrong answer. Changing `clot` to `truck`
tied at zero and direct evidence selected the blood vessel. This is the one
complete reversal with the tie breaker. There is no minimum support requirement.

Eight separate agents made two [blind readings](readers.md) per pair with
opposite orders. [Both agreed](grades.tsv) with the writer on 95. Both withheld
judgment on `pupil`, examined by a schoolmaster or an optician. Agents share a
model family. On the 95 agreed pairs the grouped, direct and tie-broken results
remained 66, 68 and 76. Unmarked exclusive grouping solved 44. One other case
used `decibels`, absent in PG-19. Excluding it instead left the three marked
results unchanged and gave 45 unmarked. No case was removed from the main
comparison.

The individual files and paired results below keep the writer clusters visible.
The three columns use all offsets.

| File            | Assigned | Direct | Direct on ties |
| --------------- | -------: | -----: | -------------: |
| [A](a.tsv)      |        4 |      5 |              5 |
| [B](b.tsv)      |        7 |      7 |              7 |
| [C](c.tsv)      |        5 |      6 |              7 |
| [D–F](def.tsv)  |        5 |      5 |              6 |
| [G–J](ghij.tsv) |        7 |      6 |              8 |
| [K–L](kl.tsv)   |        7 |      5 |              8 |
| [M–N](mn.tsv)   |        6 |      6 |              6 |
| [O–P](op.tsv)   |        6 |      6 |              7 |
| [Q–R](qr.tsv)   |        5 |      4 |              6 |
| [S](s.tsv)      |        5 |      7 |              5 |
| [T–V](tuv.tsv)  |        2 |      4 |              3 |
| [W–Z](wxyz.tsv) |        7 |      7 |              8 |

## Reproduce

With the [PG-19 training index](../../../completion/README.md), run from the
repository root. To ask for the ending of one report, use `panel --prompt` with
a prefix like the one above. Without square brackets the program uses the union
of eligible clues. The earlier reports and explicit delimiters are needed for
this format. [reader.py](reader.py) can regenerate the packets with `make`. In
[grades.tsv](grades.tsv), F indicates agreement with the author and U
uncertainty.

```bash
sha256sum --quiet -c ai/training/parallel/revision/context/before.sha256
python3 -m ai.training.parallel.revision.context.probe
python3 -m ai.training.parallel.revision.context.panel --trace
python3 -m unittest ai.training.parallel.revision.context.test_probe
```
