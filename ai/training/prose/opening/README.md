# Writing a Collection from the opening again

A writer sees a paragraph from
[Barapujia](https://en.wikipedia.org/w/index.php?oldid=1249312408) beginning
`Niz Barapujia village has higher literacy rate compared to Assam. In 2011, literacy`.
The most common six-position continuation after matching the last five gives **a
different village**. In training, 71 other paragraphs agree on
`rate of [their opening] village was` when their opening is represented by two
positions. Reuse the two Masses `Niz Barapujia` from the prompt and the
continuation is right. Training never contained the spelling `Barapujia`.
[This case and three others](examples.md) show the effect of changing the length
of a Collection, of voting before substitution and of placing a plausible return
where the writer of the paragraph did something else.

The [paper](../../../symbols.md) distinguishes **position** in a single passage
from evidence of **Mobility** across passages. We test one concrete inference.
If different Collections often occupy the same two relative positions in
different passages, can we observe just the first occurrence in a new passage
and predict the second? We also ask what this repetition tells us about
[Meaning](reference/), what to do when the [paragraph may be ending](endings/)
and [how to keep writing](following/) using the generated text. A
[separate study](interior/) examines aligned positions inside the gap when whole
replies tie.

## The rule

This is a [transfer](plan.md) from
[English Wikipedia introductions](../../recurrence/single/README.md) to
[all retained paragraphs](../../corpus/links/README.md) in a larger snapshot.
The same English Wikipedia article can be present in both snapshots. Articles
remain in the same partition by ID. Our new test is within that source, genre
and language. We separate first and later paragraphs and check articles whose
IDs did not occur in the earlier retained introductions.

We match case-folded spellings. This loses distinctions such as an initial
capital that separates a name from another use of a word. The choices of widths,
count thresholds and vote order below come from the earlier experiment. The
paper supplies the ideas of Mass, signed positions, shifting origins and
Collections. It leaves such numerical decisions open.

Write the visible part of the current paragraph as `X B G C`. X is an initial
Collection of one to five positions, beginning and ending in a word made
entirely of letters. At least one of its words must be all letters and seen
fewer than 100,000 times in training. Punctuation counts as a position. Match at
least two positions immediately after X (B) and three at the cut (C). The
interval G between them may vary. A matching training paragraph can have a
different initial Collection Y. We require observations **from at least three
training articles and with at least three distinct Y** that repeat Y starting
within the next six positions.

Extend B and C and then give preference to observations matching all of `B G C`,
or as many positions as possible from both ends. Call the number matched L. This
final group can be as small as one site. Keep observations that do not return Y
as well as those that do. Each votes for up to six following positions or an
earlier End. Replace the first return of Y with positions of X **before**
counting votes. Keep following words at their distances from the right edge of
that Collection. Only the winning whole reply is spelled out using this prompt's
X. Ties go to the earliest supporter in the training ledger.

The literal comparison [One](../literal/plan.md) matches the longest
uninterrupted suffix of the visible text observed at least once in training. Its
length is W. One takes the most frequent whole reply for this suffix. **Use the
aligned vote if L exceeds W or if the winning vote contains a return of X.
Otherwise keep One.** Every writer has only the visible prefix and the training
observations. Each cut starts afresh. The [extension](following/) also tests
sustained generation beyond those first six positions.

## Development results

Training on **3,391,170,214** positions across **48,642,388** paragraphs
retained 572,865 pairs of minimum B and C and 96,814,886 supporting sites at the
original threshold. On the 2023 development partition the new implementation
reproduced all 1,923,761 original replies and 32,216,268 supporting sites. On
2026 development it found an eligible frame at 832,803 of 34,488,176 cuts in
494,077 paragraphs across 71,603 articles. It switched at 618,438 cuts. A switch
can supply the same words as One.

| Exact answer required         | Available cuts |       One |   Opening |     Change |
| ----------------------------- | -------------: | --------: | --------: | ---------: |
| Next position, including End  |     34,488,176 | 9,354,190 | 9,364,547 |    +10,357 |
| Two ordinary positions        |     33,503,871 | 4,271,245 | 4,280,789 |     +9,544 |
| Three ordinary positions      |     33,017,790 | 2,999,910 | 3,007,485 |     +7,575 |
| Six ordinary positions        |     31,573,483 | 1,889,376 | 1,893,930 | **+4,554** |
| Through six or an earlier End |     34,488,176 | 2,657,132 | 2,660,086 |     +2,954 |

For the primary endpoint, the gain is from **5.984% to 5.998%** of all
six-position continuations. Of 557,730 switches with six ordinary positions
available, 472,661 changed the answer. Opening got 8,807 of these right, One got
4,253 right and both missed the rest. Within articles, 3,341 had net gains and
1,923 had net losses. Cuts overlap, so a run of related successes can produce
several correct answers. Taking only the first switch per article, selected
before checking remaining length, the gain was 1,258 against 459 losses on
43,059 six-position opportunities.

An [additional concentration check](families/) takes the first switch per
distinct pair of minimum B and C. That leaves 3,210 gains and 1,106 losses on
167,621 opportunities. The first two positions after X alone give much broader
groups. Just ten such groups account for half the 8,807 gains.

| Subset                                               | Six available | Gains | Losses |    Net six | Net through End or six |
| ---------------------------------------------------- | ------------: | ----: | -----: | ---------: | ---------------------: |
| First retained paragraph                             |     3,319,162 | 6,288 |  2,059 | **+4,229** |                 +4,316 |
| All later paragraphs                                 |    28,254,321 | 2,519 |  2,194 |       +325 |             **−1,362** |
| No shared paragraph or run of 32                     |    29,320,240 | 7,165 |  3,237 |     +3,928 |                 +2,366 |
| No shared run of 32 so far                           |    30,516,321 | 8,093 |  3,875 |     +4,218 |                 +2,797 |
| Switched, article missing from earlier introductions |        70,051 | 1,031 |    528 |       +503 |                   +356 |
| Switched on a return                                 |        46,948 | 3,765 |    660 |     +3,105 |                 +2,951 |
| Return after a tie                                   |        20,565 |   205 |    258 |        −53 |                   −310 |
| Return with a spelling absent from training in X     |         1,386 |   162 |     10 |       +152 |                   +167 |

The through-End column uses every cut in the named group, including earlier
stops. The groups overlap. The gain in exact sixes is concentrated in first
paragraphs. For later paragraphs, accepting the opening can have the wrong sign
depending on how we score a short answer. See [the End comparisons](endings/).
First-position results also depend on the measure. Choosing the most common next
position, then filtering to replies that agree before continuing, improves from
10,950,083 correct next positions with One by column to 10,950,412 with the
corresponding opening rule. This is **+329**. On later paragraphs by themselves
the column change is −4,715.

### Which part helps?

Keep the same supporting observations and decide **when** to switch by the
original winning vote. Change only **what** is supplied. On the same 31,573,483
opportunities the net changes from One are

| Supplied reply                                                                   |    Net six | Net next position |
| -------------------------------------------------------------------------------- | ---------: | ----------------: |
| Most frequent literal reply in the aligned group                                 |     +1,035 |            +7,256 |
| Replace a return in its earliest supporter only after choosing the literal reply |     +3,704 |            +9,497 |
| Group by return positions before choosing                                        | **+4,554** |       **+10,357** |
| Same vote, take X one position later in the prompt                               |       +276 |            +7,463 |

Voting before substitution gains 1,030 and loses 180 against substitution
afterwards. The latter comparison changes 12,919 six-position replies. Requiring
only L > W for a switch gains 3,364 sixes over One. Requiring only a returning
winner gains 3,105. These rules overlap. Using the earlier pool before
preferring full matches and requiring two votes for a return gains 2,326. Always
switching at every eligible frame **loses 2,006**, even though voting by return
still beats literal voting at those same cuts by 3,519.
[All paired counts](results/dev.paired) include the unchanged replies.

Counting with a training frequency cutoff of 1,000,000 instead, roughly scaling
with the increase in corpus size, admits more common spellings. It produces
849,151 switches and gains 5,092 sixes over One, with 10,829 gains and 5,737
losses. It gains 11,347 next positions and 2,629 replies through End. We
[kept the earlier cutoff](freeze.md) primary.

### Can this supply a new sequence?

For 23,972,324 six-position continuations the author's six positions together
had never occurred in training. One necessarily misses all of these. The opening
writer gets **3,060** exactly right, all on return proposals, over 1,012
articles. This includes 2,560 cases in paragraphs with neither a shared
32-position run nor a complete training copy. Cases with an unseen spelling
**inside X** are a different check. A copy can be partial and an unseen
combination can consist of familiar Masses. The [exposure study](../overlap/)
checks complete generated answers against training and visible local text.

### Does it know where to put X?

Look at proposals where all of X fits within the six positions and the author
supplies at least six. Avoid counting the same predicted placement from nearby
cuts by keeping the first proposal per paragraph, target position and width
**before** requiring six. For 27,818 such events the author includes X somewhere
within the six positions in 5,842 cases. The vote puts it at the right start
**3,634** times. Only 1,415 entire sixes are right. The placement is right in
13.1% of all proposals and 62.2% of those where at least one right start exists.

| Where to start X                                                                        | Correct placements |
| --------------------------------------------------------------------------------------- | -----------------: |
| At the cut                                                                              |              1,034 |
| One position past the proposal, wrapping to the first allowed start                     |                541 |
| At the proposal, using the shifted source                                               |                240 |
| Reassign the proposed starts within width and first or later paragraphs, in expectation |            1,117.9 |
| Best constant for each such group, in hindsight                                         |              1,561 |
| Proposed start for each opening                                                         |          **3,634** |

Correct placements include 2,888 of 15,150 single-position proposals and 746 of
12,668 wider proposals. Allowing overlapping cuts gives 9,222 of 41,278 correct
placements. Restricting to one per article gives 2,097 of 15,241. The
[design](followup.md) and [offset check](offsets.md) explain these different
denominators. Placement success measures where a particular spelling recurs.
[The link audit](reference/) examines whether the Masses then belong to
Collections with the same referent.

A separate [census of unproposed opportunities](books/) looks for **every**
place where a permitted X actually occurs in the next six, including when the
writer found no frame. It gives 94,355 distinct positions and widths. This puts
the same 3,634 correct placements at 3.85% of the available returns. The
advantage over fixed offsets applies to a small fraction of the paragraph
positions at which a return would have worked.

See the [two-block completion](following/examples.md#try-a-different-name) to
try a name absent from training, then
[keep the earlier voters](following/carry/) to see how retaining a prior
alignment changes the next decision.

## Inspect or repeat the comparison

- [Try a text prompt](../live/),
  [reproduction commands and integer prompt format](reproduce.md)
- [Frozen decisions](freeze.md), [code and development checksums](freeze.sha256)
- [Complete pre-test manifest](ready.sha256) including further continuations,
  concentration checks and the separate book protocol

- [Training counts](results/train.txt),
  [earlier implementation check](results/earlier.txt)
- [All-cut scores](results/dev.total),
  [scale comparison](results/dev.scaled.total),
  [paired counts](results/dev.paired), [placements](results/dev.placement),
  [offset controls](results/dev.offsets)
- [Examples with revisions](examples.md), [checks on reference](reference/),
  [stopping](endings/), [continuing](following/) and [concentration](families/)
- [The same opening rule in books](books/) and how often these opportunities
  occur
- [Tied replies](interior/),
  [sensitivity to particular occurrences](interior/sensitivity/),
  [alignment of tied replies](interior/mutual/) and
  [keeping One on ties](interior/resolve/)
