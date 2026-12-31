# When should the writer ask again?

The [column experiment](../../mutual/columns/plan.md) raised recovery of the
next position on development but left the exact six-position choice worse than
requiring complete agreement. In
[one development example](../../sensitivity/plan.md) about Norwood a
six-position reply and repeated single positions lead to different
continuations. Both eventually make mistakes. This motivates a question about
the
[paper's Collections](../../../../../../symbols.md#alignment-of-collections). If
two sets of observations agree through k positions, what happens when we treat
those positions as a single unit before asking again? These particular writer
choices and controls extend the paper. This plan follows those development
results and precedes the new comparisons on either split.

## Fixed writers

Start once at every double tie of the
[outside comparison](../../mutual/plan.md), including those with no outside
agreement and those before End. At each request give the writer just the
paragraph opening plus what it has already written. With `pair`, take the full
alignment choice from the [repeated comparison](../../mutual/columns/plan.md).
Call its last shared prefix length k. With `prefix`, use instead the longest
common prefix and its corresponding alignment choice. In either case k is zero
without any agreement or outside the double ties. Complete agreement through an
earlier End gives k = 6. Use `both_tie` as before outside double ties. Stop at
End, silence or 24 positions.

- The main comparison is `pair` writing `max(1, k)` positions (`shared`) against
  writing one position or all six before asking again. The primary endpoint is
  exact six real positions, both paired differences on the same double ties.
  Punctuation counts.
- At the edge of agreement also try taking one more position (`past`) or one
  fewer (`near`), limited to 1 through 6, retaining one position at zero
  agreement. Separately try six at zero agreement (`block`). Check fixed two and
  three. Repeat with `prefix`.
- Include fixed one and six for One, One by column, the original opening rule
  and its column comparison, `both_tie` and the complete outside agreement rule
  `common`. Check exact first positions through End, runs of two, three, twelve
  and twenty-four real positions, and complete agreement through any earlier End
  or the limit. Report paired gains and losses and article signs at six. Keep
  first double tie per article before length filtering, first and later
  paragraphs, the previous overlap screens and separate results by initial k.
  Distinguish any second call from another double tie.

## Local comparison at the boundary

For initial k = 1 through 5, distinguish a failure within the shared prefix from
reaching its end exactly. At every such **reached** boundary compare the very
next position (including End) of the original proposal in G with:

- The earliest eligible outside literal contributor in D sharing this particular
  prefix. The two must now differ.
- Each newly requested writer at the same visible prefix extended by k.
- For k at least two, make the analogous comparison one position earlier, while
  support remains. Compare also the final position within complete agreements
  that reach it. An earlier End terminates a comparison.

These conditional measurements isolate a single decision common to all the
alternatives. They use the reference for scoring and grouping. They do not
supply a stopping signal to the writer. Also check the same literal width
identity on every shared step reached. If a k-position continuation has a
literal witness at width W, the next width must be W+k. A longer match would
already have matched more than W at the previous position. The new sites are
exactly those earlier W sites followed by this continuation, advanced by k. In
particular the [One column rule](../../../../literal/plan.md) must give the same
successive spelling at stride one or six, since both keep these same sites and
use the same earliest contributor. A change after asking again requires a
different choice than this iterated literal column vote.

## Exact measurement and live check

The fixed ledgers already contain the answer to every request exactly matching a
paragraph prefix. Follow a writer's choice up to the first difference from the
author, stopping there for every exact run measure. Advance to a later ledger
choice **only** after all intervening positions matched and no End was written.
By induction this supplies exactly the same evidence as live writing until the
first error. There is no correction with the author's words and no estimate of
post-error quality by this method. Compare directly against [live](../README.md)
drafts, which really continue after errors, on a deterministic sample including
each support length and ordinary later choices. Cross-check six-position totals
with the earlier single-offer comparison and test the stepping rules on invented
sequences.
