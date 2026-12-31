# When would order change the reply?

This is a supplement to the [grouping plan](plan.md). It follows the pilot and
the ordinary 2023 introduction run. In the latter, the first contributor
sometimes decided whether an otherwise identical winning answer would actually
be written. The analyses below are fixed before the first reversed introduction
run and before either 2026 result.

## Inspect which votes merged

Use only the existing proposals and recorded replies. Consider the whole
six-position vote **before** any fallback.

1. Going from `position` to `mass` pools marked contributions from different
   positions with the same spelling. If the winning spelling changes, the new
   winner must combine votes that had different origins. Its marked cells all
   occupy the same columns.
2. Going from `mass` to `written` removes the distinction between transferred
   and literal cells. If the winning spelling changes, at least two different
   patterns of marked cells must have contributed to the new winner. If all its
   contributors made a transfer, they differ on which cells moved. If any made
   no transfer, the group combines a literal and a transfer. Split the latter
   cases by whether the first contributor made a transfer.

In both steps each new group is a union of old groups. A new winner that drew
from only one old group would have no additional votes. The previous winner
would still have at least as many, retaining precedence in a tie. This argument
applies to complete answers. Choosing the next column can discard a later
winning group earlier in the calculation.

Report the two steps separately. One opening can appear in both steps. The
**net** change in correct sixes across the two steps adds to the `raw_position`
to `raw_written` change. Gross gains and losses need not. Split each step by
whether either of the two whole votes had a tie for first place.

For the final answers **with** fallback, divide changes from `position` to
`written` by which of these methods had a marked first supporter, then by
whether the winning spellings agreed before fallback. An answer can change even
if the raw spelling stays fixed.

## Reverse the precedence of training sites

Use the same One training sites, with the same observations in each and the same
within-site priorities. Now take later training addresses first in every tie and
use the latest contributor for the output, including the fallback decision. Keep
this reversed order through every column. Apply the reversal to each of the
[original comparisons](plan.md), including the corresponding literal baseline.
All comparisons are differences between methods under a **common** order.
Outside cuts with any proposed pair both sides use the same literal choice, so
they still contribute zero to every difference.

Compare the original and reversed directions of change on each opportunity with
six real tokens ahead. Use whole `position` against `written` with and without
fallback. Distinguish a gain, a loss and zero change. The last includes both
missing the answer and writing the same thing. Count this table only where a
pair is present.

Reversing precedence provides a check on the influence of training order. It
leaves the words within paragraphs intact. Two orders cannot establish that the
result holds for arbitrary orders.

## Additional checks

The second counting program must recover all original indicator counts, paired
fields and denominators across all eligible requests. Check each order
separately. The reversed writer also reconstructs every original ballot using
the parent nomination and counting code. Check its reversed replies with the
independent Python procedure on the same sample as the first
[replay](plan.md#independent-replay).

Use the earliest gain and loss in each category passing the paragraph overlap
screen as reproducible examples. Also retain the earliest examples passing both
that screen and the six-position novelty check. These examples explain the
counts and do not select the comparisons.
