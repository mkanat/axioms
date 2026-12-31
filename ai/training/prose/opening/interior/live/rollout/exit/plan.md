# Change the writer for one position

The [commitment check](../plan.md) compared single positions reached on the same
branch. On development a fresh [opening by column](../../../../plan.md) choice
recovered 2,314 of 19,925 first unsupported positions in Pair. The previous
choice in G recovered 1,969. One position earlier, with support still present,
that same change hurt. Does intervening exactly once at this boundary help over
equal lengths of generated text? This is an exploratory extension of the paper's
[comparison by column](../../../../../../../symbols.md#1-similarity-by-column).
We have seen the conditional development counts and the other commitment
results. This plan precedes computing the new sequences. Test remains closed.

## One intervention

Use every initial partial agreement, 1 ≤ k ≤ 5, before the first difference
between a selected Pair alignment offer and any surviving outside literal offer
sharing that particular prefix. From the same initial offer take:

- k positions for the main comparison,
- k−1 to intervene one position earlier, or
- k+1 to intervene one position later.

At this point ask the **opening column** writer for exactly one position.
Thereafter take Pair with `block`, meaning k positions when there is joint
support and six otherwise, at every further request. In particular, use six for
ordinary calls outside the double ties. Keep the same remaining procedure even
if the first choice was a mistake. Stop on End, abstention or 24 positions.

At each of these timings compare a fresh Pair decision for the single position,
a fresh One by column decision and keeping the originally selected alignment
position. If the original six have already been exhausted (k=5, one position
late), keeping means taking a new Pair position. An End in the original
positions already taken stops all four versions without asking again. At k=1
going one earlier makes the intervention the very first decision. Also keep the
original six and `block` trajectories throughout as controls. Repeat for the
[longest common prefix](../../../mutual/plan.md) in place of Pair.

## Common horizons and checks

The primary comparison uses the **same k+2 positions** or earlier End for all
three schedules on a given request, including the first unsupported position and
one more. Require every position to match. Compare intervening at k to keeping
or revisiting at k and to intervening one earlier or later. Also report exact
successes through k+1 or earlier End and exact six, twelve and twenty-four real
positions. Include changes at the intervention itself as a check against the
earlier conditional report.

Report paired gains and losses and net article signs. Keep the first partial
agreement per article before imposing a horizon, the original overlap checks,
first and later paragraphs, results by k, and 2 ≤ k ≤ 4 separately. In that
subset all three timings follow a nonempty part of the initial offer, and all
three interventions have a position within the original six.

All decisions at a cut use the same frozen sites, votes and choices as before.
Use the [exact trajectory argument](../plan.md) up to the first error. Replay a
deterministic sample against full live drafts, including off-path choices. For k
and k−1 require agreement with the earlier conditional results. A superior
single decision need not improve agreement one position later.
