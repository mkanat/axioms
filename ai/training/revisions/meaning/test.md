# Which part of a revision carries Meaning?

A changed word gives us two kinds of evidence. We know which expressions an
editor put in the same place. We can also look for the positions in which the
editor preferred each expression. **The first helped us identify references. The
second helped us write the editor's choice. Neither made substitution
reliable.** The [examples with _before_](README.md) illustrate why.

These are the [planned comparisons](plan.md) on reserved English Wikipedia
articles. We used the same article split in both snapshots. Our ordinary
position comparison counts shared Masses at the same signed distances of one and
two, after removing articles shared by the two samples.

## Which change should we write?

The writer sees the old expression and the positions around the changed
interval. It must supply the whole new expression, including its width.
**Someone has already located the change.** This is easier than deciding what,
if anything, needs rewriting.

| [Writing rule](results/test.writing.txt)                                 | Answers issued | Exact on all 24,598 | Gains | Losses |
| ------------------------------------------------------------------------ | -------------: | ------------------: | ----: | -----: |
| Most pages with that exchange, either direction                          |         21,074 |               9,394 |       |        |
| First compare the four surrounding positions on one occasion, then pages |         21,074 |              10,236 | 1,803 |    961 |
| Most pages changing in the requested direction, abstain on a tie         |         19,235 |               9,476 |       |        |
| Compare surroundings in that direction, abstain on a tie                 |         19,559 |              10,402 | 1,690 |    764 |

Each pair has its own control. The first pair fixes coverage. The second changes
coverage. Across the first pair, 1,364 articles improved and 682 worsened.
Removing the ten most helpful starting expressions leaves 506 extra correct
answers.

The [witness replication](witnesses/README.md) explains part of that gain. When
the two choices differed and just one or two exterior positions matched, a
single best article gave the positional choice 319 wins and 433 losses. Several
articles attaining the same match gave 710 wins and 271 losses. However,
requiring both choices to have at least two articles and total support within a
factor of two **reverses the first comparison**, to 121 wins and 64 losses. With
the same original and both alternatives fixed across 128 pairs of contexts, the
result improved 33 times with more witnesses, tied 72 and worsened 23.
[These controls](witnesses/test.txt) give little reason to reject every single
witness.

Can we write a replacement never seen with this original? Among 8,157 such
changes, using shared intermediaries produced 43 exact spans. Comparing a
partner's positions on one page first gave 60, winning 33 and losing 16 at the
same 3,019 replies. The separate rule that retries an undecided direct answer
changed 91 replies and added **zero** correct spans.

## Which relation did the exchange identify?

| [Task](plan.md)                                                                                                                  | Evidence from exchanges | Ordinary positions |
| -------------------------------------------------------------------------------------------------------------------------------- | ----------------------: | -----------------: |
| [Which of two expressions links to the same article?](results/test.arcs.choices.txt) 736 starting expressions, 1,654 comparisons |                  71.90% |             48.87% |
| [Same question through shared substitutes](results/test.pathways.choices.txt) 63 starting expressions, 486 comparisons           |                  52.33% |             46.17% |
| [Which actual replacement belongs to each of two articles?](results/test.assignment.txt) 503 strict pairs                        |                  82.90% |             70.97% |

Ties earn half credit. The first two rows average within each starting
expression before averaging across expressions. They have different eligible
pairs. On the first row page support gave 1,005 wins, 492 ties and 157 losses.
Both rivals have known destinations. In the
[open trial](results/test.arcs.open.txt) only 6,623 of 696,553 issued broad
choices had this check and 1,217 of those shared the destination. Most open
answers have unknown status.

## Will the sentence still say the same thing?

Each [blinded agent reader](rubric.md) saw just one alternative per item. We
required both readers of a substitution to agree it was fluent and preserved the
claim. The rival had stronger agreement in ordinary positions. These are agent
assessments. We have no human replication.

| [Separate panels](test.readings.txt) | Same claim, proposed vs rival | Fluent, proposed vs rival |
| ------------------------------------ | ----------------------------: | ------------------------: |
| Observed exchange, 128               |                      32 vs 21 |                 98 vs 107 |
| Through intermediaries, 96           |                        5 vs 3 |                  51 vs 68 |

In the first panel both choices preserved the claim 9 times, only the proposed
exchange did 23 times, only the rival did 12 times and neither did 84 times. The
direct rule found additional equivalents at a cost in fluency. In the
[boundary distance study](offsets/README.md) the three
[other panels](offsets/test.readings.txt) gave 3 vs 6, 3 vs 4 and 7 vs 5
equivalents in 128, 75 and 128 comparisons. These offer little support for a
general substitution rule.

## Can we borrow a partner's Mobility?

In the [fresh position comparison](results/test.transfer.txt) neither original
has direct evidence for the outer positions in the retained sample. By design
the originals tie. Borrowing the most frequent exchange partner's positions gave
490 wins, 4,679 ties and 255 losses in 5,424 pairs, or 52.17%. Choosing the
partner by ordinary positional agreement gave **52.14%**. With indirect partners
the scores were 50.77% and 51.15% in 2,270 pairs. Transferring positions
resolved some ties. These results give no clear advantage to choosing the donor
from revisions.

The [audit and file index](STATUS.md) records the seals, 2,220 recovered
judgments across the five panels and an independent replay of 155,648 fields
from 4,096 writing requests. Repeated terms and shared editing conventions can
correlate results even on different pages.
