# When an opening returns, what can a link tell us?

This audit instantiates [the editorial check](../followup.md). No full 2026
opening votes or placement scores have been computed yet. Use the original
100,000 limit and the first proposal per predicted position and width. Keep
those where six ordinary positions follow the cut and the whole proposal X
appears at the predicted offset. Exact agreement on the other words is
unnecessary. Count repeated events on one article explicitly.

## Within the paragraph

For each successful placement record the source at the beginning of the
paragraph and the later copy at the predicted position. Read links only for
evaluation. For **each** occurrence distinguish

- a label spanning exactly those positions,
- a label containing them along with other positions,
- some overlap with the requested positions but no single enclosing label,
- absence of a retained label there.

Require two distinct labels with exact page destinations to compare the two.
Report the number of times the destinations agree. A redirect can remain a
distinct destination. Two different destinations may concern nearby concepts.
When X occupies only part of a label we can learn about its place in a
Collection, with weaker evidence for the Meaning of X in isolation.

There is an important limit. [The extractor](../../../corpus/links/parse.py)
requires that the original display text occur exactly once as a substring of the
original paragraph. Replaying it against the raw source permits two checks.

1. Could a link showing exactly X qualify at each position? The same spelling
   after folding case and replacing whitespace need not match character by
   character. A display can also recur _inside_ a longer word. Count literal
   repetitions before enforcing token boundaries.
2. Did any candidate English article link actually present a repeated display
   which, under at least one complete-token placement, could have directly
   labelled that occurrence of X or included it in a larger span? Count these
   cases separately. This only establishes ambiguity. We do not know which
   candidate position the publisher intended.

## Across the article

Within earlier and later retained paragraphs of the same article, locate all
other appearances of the same case-folded X. Find the nearest **verified**
enclosing link in each direction, by paragraph and then token position. Report
the availability of exact X labels separately. Compare destinations for source
and earlier, source and later, copy and earlier, copy and later, and earlier and
later. In the last comparison neither endpoint is necessarily a label of the
predicted event. Also report when all enclosing labels across these other
paragraphs have a single destination or disagree.

This analysis cannot extrapolate from the available labels to all placements.
The [separate comparison](roles.md) with competing labels asks whether other
observed placements let us distinguish uses within an article.
