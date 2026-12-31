# What shaped the writer

These figures describe development. Both partitions contributed to the study
design. The [final protocol](freeze.md) keeps the other partitions separate. The
[paper](../../../symbols.md) suggests how to represent the observations. Which
of the many rules for applying them survives a comparison is an experimental
question.

## After the first few words

Count a success only if all six of the next positions match. Use every nonempty
Simple opening with six real positions left.

| Writer or intervention                                                        | Calibrate (334,643) | Dev (70,419) |
| ----------------------------------------------------------------------------- | ------------------: | -----------: |
| Simple alone                                                                  |              14,803 |        2,782 |
| Copy from the latest ordinary alignment                                       |              60,133 |       13,251 |
| Independent evidence                                                          |              63,369 |       13,662 |
| Allow a paired decision on the first position only                            |              64,724 |       13,957 |
| On the first two                                                              |              65,985 |       14,220 |
| On the first three                                                            |              67,166 |       14,468 |
| All six, with renewed alignments                                              |              70,521 |       15,257 |
| At the paired handovers, take the most frequent actual word                   |              70,379 |       15,187 |
| At the paired handovers, keep a movement of zero but suppress the steps ahead |              64,119 |       13,910 |

On calibration, applying the paired writer to the remaining five positions,
after the same paired first decision, recovered 8,957 cases and cost 3,160. The
six decisions are related. One later intervention can help several overlapping
prompts and failure at the first word prevents the rest of a reply from
counting.

Two observations belong together. Preventing positive movements lost many
answers. Keeping the same comparisons of positions and using the most frequent
**literal** word from those observations lost much less. This suggests that a
lot of the evidence is about **when** to depart from the independent decision.
There is also a smaller subset of movements that place a Mass never offered as
an actual word in the relevant observations. See the
[independent implementation](replay/) and [direction tests](direction/) for
controls distinguishing these.

## What did it write that it had not already seen?

On calibration, 55,428 of the 70,521 exact sixes occurred continuously in the
supplied ordinary source. That left 15,093 outside the source, against 8,556
outside the source using the independent writer. Most of these answers still
appeared somewhere in training.

The stricter check also removes sixes seen in either training register or the
visible prompt. In particular, the **author's** unseen opportunities and the
**writer's** unseen proposals have different denominators.

| Same-title cohort | Author unseen | Issued unseen | Exact | Share of author unseen | Share of issued unseen |
| ----------------- | ------------: | ------------: | ----: | ---------------------: | ---------------------: |
| Calibrate         |       208,307 |        22,957 |   674 |                  0.32% |                  2.94% |
| Dev               |        43,447 |         4,904 |   174 |                  0.40% |                  3.55% |

Of the 674 successes, 142 had six entirely alphabetic words and 361 introduced a
word absent even individually in the source and supplied prefix. Of these 674,
418 needed one decision that differed from the independent method. The other 256
needed multiple changes, including 83 with a later source position and a literal
amendment. With only the first turn available for paired decisions, none of the
674 were recovered. With three turns available, 38 were.

The independent combination chosen for **overall** sixes recovered zero
previously unseen sixes. That does not make pairing necessary. The earlier
independent `stable` rule recovered 157. The simpler paired `vote` rule
recovered 765. Which behavior is desired changes the comparison.

Here is one example from the [prespecified selection](freeze.md). The ordinary
article on [The Left Hand of Darkness](https://en.wikipedia.org/?curid=23713951)
was available. With `the left hand of` on the Simple side, the paired writer
produced `darkness is a science fiction book`. The
[Simple author](https://simple.wikipedia.org/?curid=111973) wrote the same six.
Only the final word differed from the independent decisions on that path. The
spelling of the whole answer was new in this check. It was still a short,
familiar construction. Other selected openings remain in the local working files
because they include passages. See [corpus attribution](../../corpus/simple/).

## What did the pairs contribute?

Training from 112,172 [strict reciprocal matches](../align/direct.md) instead of
the supplied links yielded 14,993 exact sixes on development. The supplied links
for the very same ordinary rows yielded 14,978. Their difference was 71 gains
and 56 losses, with net gains and losses on 23 articles apiece. Withholding
early words, capitalized spellings and numbers from the matching procedure
reduced the observations to 36,918 pairs, with 13,027 successes against 13,409
on the corresponding original pairs. These are comparisons of the actual
recovered subsets. Both the size of those subsets and the particular articles
retained can matter.

Rotating the partners in all 154,231 training pairs retained the two text
collections. It gave 13,632 exact sixes against 13,662 from its unpaired
control. The ordinary paired comparison on that set was 15,257 against 13,662.

For the different-title articles on calibration, pairing helped by 401 sixes in
45,524. The smaller development cohort had only 22 more in 10,357. In another
check, for 198 subjects the Simple title exactly named a different ordinary
article. The visible Simple prefix plus that same-title rival gave 159 correct
sixes out of 7,761. With the actual same-subject article the writer recovered
1,064. Many rivals were lists or disambiguation pages. After the
[additional checks](../align/matched.py) left 43 subjects with eligible sixes
and no such indicators, the result was 174 against 44 out of 1,908.

## What breaks over a longer reply?

After eight words on calibration, paired writing matched the author through 36
positions or an earlier End on 1,117 of 8,684 articles, against 627 using
independent evidence. Of the 1,117, the writer finished 1,051 early accounts
exactly. With at least 36 author words left, 66 of 3,668 were exact. The
independent combination matched 73 of those longer replies.

A six repeated within the free reply on 315 occasions for paired and 17 for
independent. The authors did so on 30. This and the [fictional subjects](new/)
motivated the [recurrence experiment](recurrence/plan.md). A reply can also be
fluent but unrelated to the supplied source. See the
[independent reading](../reading/) for checks outside exact agreement.

## Verification

The [independent reproduction](replay/) matched all 543,685 development
openings, including Start, across both title cohorts. It regenerated 5,436,850
six-position replies and 141,444 long replies for comparison. A separate
[interval check](checks/) regenerated the original proposals including failures.
While building the paired-comparison table we found that counting only five
ineligible openings at the end inflated the denominator. We corrected it to six
on sufficiently long articles, including the final End question. The rebuilt
table verifies every common hit count and opportunity count against the
independent dense scoring routine.
