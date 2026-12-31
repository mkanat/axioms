# When a repeated alignment must reproduce earlier sites

The [first rehearsal](plan.md) found 28 alignments after 29 marked transfers.
The following check asks how much of that recovery is forced by the original
placement. The check was designed after those rehearsal totals were visible. It
uses training sites and visible prefixes only.

Write L for the original width, p for the physical address of its final training
Mass, d for the distance of the changed Mass from the next position, and j for
the number of Masses appended through the first marked return. Let H = L + j.
The writer appends the donor's first j−1 Masses and then X in place of Y. Thus
p+j is another real training position.

Suppose X occurs exactly twice in the new H positions. The two occurrences are
at distances 1 and d+j from the next position. Any tied donor reaching H must
have exactly one changed position, at distance d, in its original L positions.
Consequently it was already among the original maximum-width voters. A longer
one-difference match there would contradict maximality of L.

Conversely, consider one of the original voters at that d. Suppose its first j−1
continuations are the inserted words before the mark. Require its jth
continuation to be its own Y, and that Y to be absent at every unchanged place.
Its shifted site then witnesses the repeated origin at H. If the new search
minimum exists and is no greater than H, every such site is found. This gives
the exact set of sites reaching H. The final vote can narrow the set if any of
them extend farther left. The first position of such a longer extension must
change from X to Y. Agreement at that position would again contradict maximality
of L.

We also have a direct control at the original donor. In a search freeing only
the last place, its ending agrees at every position between the two changes. Its
width is **exactly d+j−1** because the older change at distance d+j stops it.
The search includes that site if and only if its minimum exists and is at most
d+j−1. A longer competitor can still displace it.

Check these statements by reconstructing the original elections and the visible
shifted prompt. Compare addresses before and after the maximum-width
restriction. Check whether the original winner itself survives and whether
distinct pages and spellings still support the alignment. Finally check the
unconsumed part of the initial six. When the shifted original donor wins, the
remaining raw words must be identical. Keeping the new raw reply can differ from
the original transferred one at later marked returns.

Run this diagnostic on every generated rehearsal opening. In the planned
[development sample](plan.md) run it on the 32 selected midpoints of the
generated group. Additional starts sampled for the comparison with looser
ballots do not enlarge this group.
