# How many positions should the writer commit before asking again?

A [Pair](../../mutual/columns/README.md) of proposed continuations can agree at
the first k positions. Suppose they agree on `the green` and then diverge. The
writer can take `the` and ask again. It can take both shared positions. Or it
can trust the selected contributor for the rest of that six-position reply. Does
returning precisely when the agreement ends give better continuations?

## A constraint on recursive lookup

Consider the [continuous writer](../../../../literal/plan.md). Its longest
training match at the present cut has width W. Suppose a proposed continuation
of k real positions is observed after this suffix somewhere in training. The
longest suffix at the new cut must have width **W + k**.

- The observation supplies that many positions.
- Any longer suffix would already have supplied a match longer than W at the old
  cut.
- The new set of witnesses therefore consists of exactly the earlier sites
  followed by those k positions, advanced by k.

One by column keeps exactly this set at each step. Its tie order is unchanged
because all retained positions advance by the same amount. Consequently **its
generated words must be identical at strides one and six**, even beyond the
first block. More frequent comparison alone cannot change that writer. We check
these width and reply identities at every reached step. The same width
constraint applies along any shared prefix in Pair. Other writers can change the
choice by realigning the opening, casting a new whole vote or changing which
positions return.

## Decisions and exact runs

Give each [double tie](../../resolve/README.md) its own turn. Supply the visible
paragraph only, then feed the writer its own proposed words up to 24 positions,
End or abstention. The [live reader](../README.md) does this directly. For the
[full comparison](plan.md) we can measure exact runs more quickly. At an opening
that still matches the author, we already have the exact reply of every writer
from the frozen ledgers. Advance to the next request only after all intervening
positions match. Stop following the path at the first difference. A mistake can
never be repaired for the purpose of measuring an exact run starting here.

We compared this measurement to 840 actual [live drafts](dev-audit.txt) across
30 development prompts and 28 policies. The 1,096 decisions up to and including
any first miss agreed. Those drafts also made 9,002 later decisions after an
error. The exact measure tells us nothing about the quality of the text after
that error.

## Development

**Shared** writes k positions if k is positive and one otherwise. Outside a
double tie k is zero. **Block** changes that default to six. Going one earlier
or later uses a minimum of one and a maximum of six. The same rule applies at
every visit. A matching earlier End counts as agreement through six for
determining k and stops the writer.

| Choice and stride             |     Two |   Three |     Six |  Twelve | Twenty-four | Through End or 24 |
| ----------------------------- | ------: | ------: | ------: | ------: | ----------: | ----------------: |
| Available                     | 127,403 | 125,807 | 119,846 | 107,303 |      84,918 |           128,540 |
| One by column, one or six     |  13,281 |   5,538 |     376 |      89 |          12 |               318 |
| Pair, one                     |  13,032 |   5,457 |     470 |     128 |          21 |               486 |
| Pair, one earlier             |  13,151 |   5,570 |     501 |     129 |          21 |               478 |
| Pair, shared                  |  13,281 |   5,614 |     515 |     130 |          19 |               478 |
| Pair, one later               |  13,345 |   5,661 |     491 |     122 |          18 |               456 |
| Pair, six                     |  13,484 |   5,822 |     560 |     131 |          19 |               454 |
| Pair, block                   |  13,420 |   5,766 |     569 |     141 |          23 |               476 |
| Longest common prefix, shared |  13,036 |   5,566 |     514 |     127 |          20 |               499 |
| Longest common prefix, block  |  13,177 |   5,718 |     571 |     139 |          24 |               498 |
| Whole agreement, Common, one  |  10,898 |   4,775 |     482 |     126 |          24 |               528 |
| Whole agreement, Common, six  |  11,251 |   5,145 |     598 |     144 |          22 |               512 |

On the primary endpoint, Pair with shared stride gained 55 exact sixes and lost
ten against writing one position. Against writing six, it gained 125 and
lost 170. On first double ties per article the corresponding counts were 16
against one and 36 against 59.

The default outside joint support matters. Of 47,785 six-real cases with **no**
common first position, writing six gave 308 exact sixes and shared gave 254. In
68,691 with partial agreement the comparison went the other way, 179 versus 188.
With full agreement both wrote the whole offer and recovered 73 of 3,370. In
particular when the author's initial six were absent from training, advancing by
one at zero support lost many successes. Shared recovered ten of 88,853 to 54 at
stride six.

The long-horizon counts are small and sensitive to repeated text. On the 84,918
twenty-four-real opportunities Pair with block gave 23 successes. After removing
shared paragraphs and common runs of 32, that fell to four of 83,007. The runs
and the overlapping starts are dependent.

## What happens at the first unsupported position?

Hold the initial Pair offer fixed. For the 73,250 partial agreements, 19,925
reached the end of the shared prefix exactly. Compare **one** position at the
same new opening. Separately, where at least two positions had support, stop one
earlier if the preceding positions matched the author. Each column below has its
own denominator. These are decisions reached on a shared path. The writer never
receives a signal that the path is correct.

| Next word or End                      | Last supported, of 12,291 | First unsupported, of 19,925 |
| ------------------------------------- | ------------------------: | ---------------------------: |
| Keep the original alignment reply     |                     6,144 |                        1,969 |
| Earliest outside offer on this branch |                     6,144 |                        1,572 |
| Ask Pair again                        |                     5,955 |                        1,914 |
| One                                   |                     5,243 |                        1,668 |
| One by column                         |                     5,945 |                        2,159 |
| Original opening by column            |                     5,808 |                        2,314 |

Keeping the last jointly supported position helps here. After support runs out,
the two original offers diverge by construction. Asking Pair again gained 652
positions and lost 707 against the alignment. Asking the original opening by
column gained 950 and lost 605. In 6,710 cases its first position differed from
both the old alignment and the earliest matching outside literal reply, with 507
of those choices correct. At 8,662 of the 19,925 boundaries the fresh vote was
again a double tie.

The [one-position intervention](exit/README.md) asks how much of this
improvement survives one position later. The
[literal width check](width/README.md) distinguishes leaving the original
literal evidence from writing a reply absent from training. See
[all counts](dev-report.txt) and [reproduction details](reproduce.md).
