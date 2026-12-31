# When should the alignment give way to the literal vote?

On development the [interior comparison](../README.md) recovered 1,303 exact
sixes where the earlier alignment got 980. Both writers had replaced the
continuous suffix vote. That original vote would have recovered **1,829** on the
same cuts. The answer changes when both choices are unresolved.

## One question before resolving a tie

An active tie requires two or more different proposals leading the whole
alignment vote, a nonempty interval inside the protected positions and the
earlier decision to use that alignment. A proposed return of the opening X is
still represented by positions of X when counting the vote. The [plan](plan.md)
gives two comparisons on that fixed set.

- **Keep** defers to [One](../../../literal/plan.md) on every active tie. The
  writer still supplies a continuation. It leaves the earlier alignment decision
  alone everywhere else.
- **Both Tie** checks whether One's whole vote is also tied. If so, use the
  alignment resolved by Tie. Otherwise keep One. Compare using the earlier
  alignment, shared spellings or reversed intervals instead of Tie on the exact
  same double ties.

A unique whole reply can still be supplied by just one observation. Likewise,
two different tied replies can begin with the same word. The conditions concern
the whole vote through six positions or an earlier End.

## Development results

| Continuous vote on an active alignment tie | Six available |   One | Edge |   Tie |
| ------------------------------------------ | ------------: | ----: | ---: | ----: |
| One possible site                          |        37,878 |   516 |  126 |   165 |
| Several sites, one leading continuation    |        95,185 |   939 |  419 |   564 |
| Different whole replies tied for first     |       119,846 |   374 |  435 |   574 |
| All active ties                            |       252,909 | 1,829 |  980 | 1,303 |

On the first two rows the literal evidence is substantially stronger. On the
last group of double ties, using Tie instead of One gains 392 exact sixes and
loses 192. Among the first double ties per article it gains 124 and loses 42 on
28,289 opportunities.

| Writer over the entire development collection | Next, of 34,488,176 | Six, of 31,573,483 | Through six or End |
| --------------------------------------------- | ------------------: | -----------------: | -----------------: |
| One everywhere                                |           9,354,190 |          1,889,376 |          2,657,132 |
| Edge                                          |           9,364,547 |          1,893,930 |          2,660,086 |
| Tie                                           |           9,366,553 |          1,894,253 |          2,660,558 |
| Keep                                          |           9,363,864 |          1,894,779 |          2,663,149 |
| Both Edge                                     |           9,365,114 |          1,894,840 |          2,663,187 |
| Both shared Masses                            |           9,365,600 |          1,894,939 |          2,663,360 |
| Both reversed                                 |           9,365,291 |          1,894,917 |          2,663,298 |
| Both Tie                                      |           9,366,068 |          1,894,979 |          2,663,378 |

Keep gains 1,454 sixes and loses 605 against Edge. Both Tie gains 1,542 and
loses 493. Its net is positive on 988 articles and negative on 325. Of the 1,049
net additional sixes, 372 come from first paragraphs and 677 from later
paragraphs. Removing shared paragraphs and runs of 32 leaves a net 821. Taking
the first active tie per article before checking remaining length gives Edge
295, Tie 326, Keep 365 and Both Tie 414 on 35,009 six-real opportunities.

The advantage comes at a cost. On the 187,446 active ties where the author's six
had no training occurrence, One cannot supply them directly. Edge recovered 104,
Tie 114, Keep zero and Both Tie 58. And on **all** cuts Tie still recovered 485
more first positions than Both Tie.

## Earlier introductions

This comparison followed inspecting the new development outcomes. The
[2023 introductions](../../../../recurrence/interior/README.md) had already been
studied, so applying these methods there is retrospective.

| Exact six, all cuts                        | Available |     One |    Edge |     Tie |    Keep | Both Tie |
| ------------------------------------------ | --------: | ------: | ------: | ------: | ------: | -------: |
| [2023 development](earlier-dev-report.txt) | 2,798,816 | 197,940 | 201,597 | 201,733 | 201,646 |  201,749 |
| [2023 test](earlier-test-report.txt)       | 2,774,261 | 196,881 | 200,425 | 200,538 | 200,499 |  200,594 |

Both Tie improves on Tie in both earlier sets. Keep falls below Tie there.
Whether one should trust the literal vote depends on the evidence in both
Collections and on which outcomes matter.
[Comparing the actual leading offers](../mutual/README.md) asks a further
question when both votes tie.

See [development counts](dev-report.txt),
[reproduction and checks](reproduce.md) and the
[live reader](../live/README.md).
