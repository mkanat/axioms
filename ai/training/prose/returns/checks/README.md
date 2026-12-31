# Which transfers name the same reply?

A training paragraph used Y twice. The [return writer](../plan.md) suggests
putting an earlier X from the new opening in the second place too. Two witnesses
can agree on the words to write while pointing to different copies of X, or
disagreeing about how much of X to move. **Should their votes count together?**

The [paper](../../../../symbols.md#multiple-meanings) uses position to
distinguish occurrences of the same Mass. We keep that distinction while finding
the proposed moves. We then vary which **votes** count together. Every
comparison uses the same One training sites and the same proposal at each site.
The [plan](plan.md) gives a worked example of each voting rule.

- `position` groups transferred words by their exact positions in the visible
  opening.
- `mass` lets different copies of a word agree on a transfer. It still requires
  agreement on which positions of the reply are transferred.
- `written` groups identical replies, allowing disagreement on the extent of the
  transfer. An unchanged witness can now agree with a transfer.

The first supporter determines whether the writer uses a transfer. If that
contributor made no transfer, the writer keeps the original literal winner.
Check the same comparisons without this fallback too. See
[three pilot examples](examples.md) and the
[order sensitivity plan](sensitivity.md).

## Development comparisons

Count gains and losses on the same openings with six real positions left. A
correct six must match the author in every position, including punctuation.
These are whole votes in the original order. `New` restricts the change to
author sixes absent from training.

| Decision before → after               | Changed sixes |  Gains | Losses |    Net | New gains / losses |
| ------------------------------------- | ------------: | -----: | -----: | -----: | -----------------: |
| Literal → position                    |       549,764 | 13,672 | 20,424 | −6,752 |          9,172 / 0 |
| Position → Mass                       |           922 |    130 |     53 |    +77 |            54 / 16 |
| Position → written                    |         3,800 |    465 |    236 |   +229 |            93 / 22 |
| Position → same offset within any X   |         8,673 |    201 |    170 |    +31 |            79 / 37 |
| Position → also mark X = Y            |         5,186 |    479 |    708 |   −229 |             16 / 1 |
| Written → accept any marked supporter |         1,530 |    297 |     73 |   +224 |              0 / 0 |

Counting written answers together helped a small fraction of openings. It added
**229** correct sixes in **31,573,483** opportunities, about seven per million.
The change left the broad return writer behind the literal answer. The
comparison gained 375 and lost 169 after excluding paragraphs seen whole or
sharing 32 consecutive training positions. The first different reply per article
gave 158 gains and 80 losses. On all differences, 201 articles improved more
often and 103 worsened more often. Choosing by column instead gave 2,283 gains
and 700 losses on the **next** position, including End, across 34,488,176
openings.

The [earlier introductions](../../../recurrence/plan.md) had given 69 gains and
55 losses on 2,798,816 sixes for position to written. The original return writer
there had beaten literal by 3,811. These Wikipedia samples differ in paragraphs,
training observations and period. They share subject matter and articles.

### Two effects of grouping

The raw winner can change. Removing fallback on both sides, switching from
position to written gained 643 and lost 183. Two steps explain the net gain
of 460.

1. Combining marked votes for the same Mass from different positions gained 133
   and lost 55.
2. Allowing disagreement over **which** columns moved gained 521 and lost 139.
   Of these, 91 gains and 18 losses had only supporters making transfers. The
   other 430 gains and 121 losses combined transfers and literal supporters.
   None of those 430 gains could be on new sixes because a literal witness
   already spelled out the entire answer.

Fallback can also change the writing when the same spelling wins both votes.
This happened on 310 of the 3,800 different sixes under the ordinary rules.
These cases contributed 37 gains and 112 losses. Marking a transfer can even
leave the selected donor's visible reply unchanged. Of 7,044 such position votes
across all cuts, 6,768 placed some of X beyond the six-position horizon.

Reversing the precedence of training sites gave 458 gains and 235 losses from
position to written, or 653 and 166 without fallback. Of the original 643 raw
gains, 397 remained gains and 246 became neutral. Thus similar overall changes
can involve substantially different openings.

### Evidence from the opening itself

An author six absent from training can occur earlier in the supplied text. Of
the 93 new gains from position to written, 23 were already completely visible.
Requiring absence from both training and the visible opening left 70 gains and
22 losses. Excluding earlier paragraphs of the article as well made no further
change to this contrast. Those earlier paragraphs were unavailable when writing.

A [follow-up on corroboration](witnesses/) asks whether two training articles
used different Ys at the returning positions. That requirement made a larger
difference on development than changing how to group the replies. The follow-up
gives [a gain and a loss](witnesses/#a-gain-and-a-loss) on author sixes absent
from both training and the visible opening.

All of these tests concern the proposed **placement** of a Collection and the
written Masses it permits. A common spelling or a shared placement cannot tell
us on its own whether two uses have the same Meaning. Adjacent openings share
positions and the same article or formula can supply many votes.

## Independent audit

The training pass compared **3,391,170,214** case-folded tokens across
**48,642,388** paragraphs with the index. It verified all spelling counts, row
boundaries, frequency flags and **198,245,869** previous-occurrence links. A
separate pilot challenge changed or removed the hidden text at 6,015 openings.
Every original literal choice, exchange and return reply agreed after restoring
the request and spelling IDs.

The [independent search](direct.py) tests each earlier occurrence directly. It
uses the supplied compact literal sites and never consults the
previous-occurrence index. At each selected opening it compares complete
candidate records, including identity, widths, flank matches and flags, and
checks every field of all seven parent decisions where a pair exists. A site
with no proposed exchange is just as important as a positive site.

| Replay                      | Compact requests | Site visits | Sites without a pair |   Pairs | Parent replies checked |
| --------------------------- | ---------------: | ----------: | -------------------: | ------: | ---------------------: |
| Small pilot, all            |           43,439 |     623,843 |              612,363 |  37,002 |                 32,627 |
| Earlier introductions, 1/29 |          135,311 |   3,300,025 |            3,189,872 | 191,905 |                196,896 |
| Development, 1/257          |          172,550 |   4,722,768 |            4,579,115 | 817,651 |                304,444 |

These counts include One and Three separately. The fractions prescribe which
request numbers to inspect before consulting the replies. See the
[sampling rule](plan.md#independent-replay) and
[separate literal audit](../../literal/controls.md).

The independent C++ ballot pass covers **all** active One openings. On
development this was 4,806,537 decisions in each voice, counting 283,222,344
training sites. The reversed-order program rebuilt every forward ballot through
a second counting procedure before writing its alternative. The
[separate scoring check](details.py) verified 43,344,984 marked replies across
fourteen One and Three rule combinations on development. All detailed fields and
all paired changes agreed.

Counts, ledgers and verifiers are available through the
[table guide](tables.md), [audit log](results/audit.txt) and
[reproduction commands](reproduce.md).
