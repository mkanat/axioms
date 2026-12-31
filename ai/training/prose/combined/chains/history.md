# Can a direct article reply create an entirely new passage?

Consider the [two direct article writers](../../history/plan.md), including
their fallback to One. In development we found exactly the same consecutive
matches when we reopened a column reply at every Mass as when we took the whole
six. A few long exact replies from both article writers were absent as a unit
from every available source at the opening. There is an explanation for both
observations. It depends on the precise rules for choosing origins, including
the six visible positions required in the current paragraph.

## One supply of positions keeps growing

At the current opening let T be the longest matching suffix width in training,
and J the longest among earlier paragraphs and the open paragraph. A site in the
open paragraph must have **six more Masses visible** after it to take part.
There is no such requirement in completed paragraphs, where reaching End is
itself evidence. Use zero width for no witness. Count observations at positive
widths.

Extend the opening by r real Masses, at most six. Neither width can grow by more
than r. This follows from the
[projection of literal matches](../../paths/argument.md). Any longer match could
be shortened by r on the right to give a longer initial alignment. The same
argument works for sites in the open paragraph. Shortening both the new opening
and its aligned passage by r preserves the distance from the tip, so the earlier
site had the required six visible positions.

When the r positions come together from one participating site, **its source's
maximal width grows by exactly r**. Shifting that site by r gives a match, and
the upper bound excludes a longer one. Both column and whole decisions retain at
least one such site. The particular site identifying a decision can change
later.

## What can make the writer change sources?

If the direct column rule has a choice it prefers J on equal widths and
otherwise takes the greater width. Once a source wins, the growth result means
it continues to win. Within a winning source, the next column is selected from
exactly the previous sites agreeing with the added words, shifted by r. Their
order still resolves ties in the same way. Thus reopening after a single Mass
repeats the column selection inside the original answer. **The direct column
writer gives the same continuation at both strides**, including End or
abstention. The same holds for One by column.

The whole rule takes J when J is greater than T or when J is at least two and
J + 1 is at least T. Once J wins, its growth keeps one of these conditions true.
A move from T to J is possible. Even then, at any step after k real Masses from
T we have T at least k + 1 as its initial width was positive. A J that takes
over therefore has width at least k. It keeps growing by the number of
additional Masses written.

Consequently, under either direct rule every new decision made after writing k
real Masses retains an alignment **covering at least those k positions**. This
holds within a reply too, by following the chosen site's next positions. A rule
that sometimes rejects an otherwise winning article reply to prevent a
repetition is outside this argument. So are the combined writers. They can
change a placement itself, among other things.

## The only way past the original text

Suppose h real Masses have been written. If the last origin was in training or a
completed earlier paragraph, all h Masses occurred there together. If it was in
the open paragraph at distance d from the tip, the entire passage occurs d
positions to the left, with d at least six. When d is at least h, that
occurrence was already fully visible when writing began.

The remaining possibility has **6 ≤ d < h**. The first d new Masses must repeat
the last d originally supplied Masses. Each subsequent one must equal the Mass d
positions earlier. The writer is going round this same sequence again. For
example, suppose there is no training or earlier paragraph evidence for the
final `a` of `a b c d e f a`. The first `a` has exactly six visible positions
after it. Taking `b c d e f a` produces the same situation again with a longer
alignment. Seven positions `b c d e f a b` were unavailable as a complete
passage at the outset.

Thus an exact continuation absent from all three original sources under either
direct rule must be an overlapping repeat of this kind. **It cannot also
correctly reach End**. An End would require a completed paragraph witness
covering the newly written text. This is a bound on these particular operational
uses of [the paper's Collections](../../../../symbols.md). Neither repetition
nor lack of repetition tells us by itself whether a claim makes sense.
