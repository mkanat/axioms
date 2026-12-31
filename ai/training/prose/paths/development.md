# Development observations

Use [the common prose openings](../files.md). The training set contains
3,391,170,214 positions in 48,642,388 English Wikipedia paragraphs. These counts
describe one partition of the corpus. Overlapping prompts can share both the
same author passage and the same evidence. One and Three refer to
[the ordinary votes](../literal/controls.md). A real position includes
punctuation and excludes End.

## Freedom to change the origin

The [bounds](results/dev/bounds.tsv) ask how many real continuations could be
written by **perfect choices among the available rows**. Each starts with One's
longest ending. Each change can retain any positive immediately preceding
ending. Every committed piece has to be witnessed together with that retained
ending.

| Real length |   Openings | Keep original | Allow change every six | Allow change every position |
| ----------: | ---------: | ------------: | ---------------------: | --------------------------: |
|           1 | 33,994,099 |    18,849,564 |             32,827,569 |                  32,827,569 |
|           6 | 31,573,483 |     2,602,625 |              5,175,255 |                  26,894,585 |
|          12 | 28,781,457 |     1,419,169 |              2,455,825 |                  21,405,140 |
|          24 | 23,675,690 |       741,032 |              1,147,814 |                  13,773,467 |
|          60 | 12,521,837 |       233,662 |                331,418 |                   3,963,390 |
|         120 |  3,997,108 |        52,038 |                 61,187 |                     605,336 |

For six positions the three ceilings are 8.24%, 16.39% and 85.18%. Ordinary One
Whole recovered 1,889,376, or 72.6% of its own ceiling. Of the 26,894,585
reachable with unrestricted changes, the minimum number of releases was zero for
2,602,625, one for 6,003,953, two for 10,617,745, three for 5,722,683 and at
least four for 1,947,579.

Among 29,320,240 six-real openings on clear paragraphs the corresponding
ceilings are 1,162,315, 3,528,336 and 24,726,417. At 120 positions on clear
paragraphs, keeping the original site is impossible by the screen itself, which
excludes any shared run of 32. Even so, changing every six allows 579 of
3,570,514. Changing every position allows 389,608. An admissible path says
nothing about which of many placements a writer will choose.

## Where did the actual successes come from?

At six real positions Three's initial alignment could supply 2,855,390 author
continuations at one or more sites, 1,090,358 on three or more articles. With
ordinary Three reopened after every position the possibilities rise to
3,840,597. Reopening adds 999,814 and loses 14,607 when a later opening has no
supported ending.

Look at the [issued answers](results/dev/routes.tsv). Of 769,860 exact
recoveries by Three Column reopened after each Mass, 681,643 retained three
original articles and 762,582 retained at least one original site. On the 7,278
that lost every original site, 6,833 sixes still occurred after a shorter
ending, 273 by themselves and 172 nowhere in training. The last original site
disappeared at positions two through six on 682, 1,099, 1,370, 1,734 and 2,393
of those successes respectively. A single change to a shorter ending somewhere
during the run sufficed on 7,274. Four needed two changes.

A writer with access to other evidence can also gain by selecting better
**among** the original choices. The combined whole rule at stride six matched
198,762 continuations missed by One Whole. Among these gains, 75,782 had a
witness after the full One ending. Another 52,813 occurred with a shorter
ending, including 17,915 where releasing just one old position sufficed. A
further 8,390 occurred alone and 60,637 were absent from training. One had no
starting alignment on 1,140. These are availability checks. They do not identify
the actual source the combined writer used.

## Finishing the paragraph

Across all 34,488,176 openings, 2,219,673 had a positive One width and could
retain that alignment through every remaining real position. Only 1,812,503
could also give the correct [terminal End](results/dev/end.tsv). Restricting to
at least one remaining real position changes those figures to 1,726,092 and
1,427,807. One Whole completed 1,390,846 openings including immediate Ends at
stride one and 1,388,080 at stride six. One Column completed 1,290,094 under
either stride. These independent totals agree with
[the survival study](../combined/chains/).

## Requiring three articles for the proposed continuation

On 33,680 [sampled openings](results/dev/sample.tsv), 30,828 with six real
positions left, the new choice looks useful for one Mass and costly for a longer
commitment. The next-position score counts End. The six-real score requires six
exact Masses. Gains and losses compare with the ordinary Three vote for the same
task.

| Rule                                           | Next exact | Gains / losses | Six real exact | Gains / losses |
| ---------------------------------------------- | ---------: | -------------: | -------------: | -------------: |
| Three                                          |      9,982 |              — |            940 |              — |
| Three articles jointly                         |     10,132 |      637 / 487 |            766 |       47 / 221 |
| Ordinary vote at the released width            |     10,127 |      626 / 481 |            765 |       46 / 221 |
| Three sites jointly, starting at Three's width |     10,137 |      619 / 464 |            767 |       46 / 219 |
| One                                            |     10,614 |    1,591 / 959 |          1,859 |       957 / 38 |

For the next Mass, 605 articles gained and 455 lost on the joint rule. Choosing
a different width accounts for most of the change. With no release it gained ten
and lost six. With exactly one it gained 498 and lost 354. Retaining ordinary
Three except when a joint choice was available within one release scored 10,130.
A qualification at any positive width with ordinary Three elsewhere scored
10,138. These two controls followed the pilot. On clear openings joint scored
9,008 versus 8,759 for Three. On clear six-real openings it scored 321
versus 359. Allowing earlier End on all openings, the whole replies scored 1,808
versus 1,804. The stopping rule matters to the comparison.

## Continuing from the writer's own Masses

[Reissuing the next vote](results/dev/generated.tsv) gave 26,237 ordinary Three
paths and 24,862 joint paths with six real written positions. Of them 10,084 and
7,398 still had an original site. Respectively 4,246 and 1,727 sixes were absent
from training. None of those absent sixes was an exact recovery in this sample.
Among the 30,828 openings with six real positions available from the author, 758
ordinary and 751 joint runs were exact, with 41 gains and 48 losses for joint.

[Joining equal states](results/dev/cycles.tsv) and using the fixed 100,000
additional decisions per writer proved two cycles among ordinary Three paths and
19 among joint paths. However 21,604 and 17,021 paths remained unresolved. The
budget ran out at different depths. The
[long exact counts](results/dev/long.tsv) are censored too. At twelve real
positions 371 ordinary outcomes were still undetermined and all joint outcomes
were decided. This motivated the [smaller fixed-length follow-up](nested.md).
