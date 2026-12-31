# Does either source suffice?

The [development coverage](../support/plan.md) left 982 extra unseen targets
available from aligned columns at a single distance to End compared with any
whole two-flank proposal. The [direction experiment](../direction/plan.md) could
elect a few such descriptions. This follow-up asks for stronger evidence. Can
one source place one changed Collection and another source place a different
one, yielding a complete correct answer beyond the reach of either source
individually?

This study follows the development choices and scores. Keep all earlier writers
and the [selections](../breadth/choices.tsv) fixed. It uses only blank requests,
the same retained training pages, the same two-flank proposals from `broad` and
their originating transfers. The primary measure of **ability** is the number of
exactly correct `exclusive` compositions, plus that number on descriptions
previously unseen as contiguous text. The primary measure of **usefulness** is
exact gain and loss against `selected` on those same eligible prompts, leaving
that choice in place elsewhere. Report every opportunity, including misses. Low
coverage or net loss matters.

## One correction

First allow an intervention on the previously chosen description S. Take the
first 64 training pages in the retained order that made any two-flank transfers.
Each one may offer an actual transfer X in its proposed short description B. X
must have been taken from the current paragraph P. Look for the **same immediate
flanks in the short rows** around X in B and around Y in S. Require at least one
real flank word. Start and End can supply the other. A position inferred from
one Mobility comparison in the long rows has become an origin for a new
comparison in the short rows.

Use the original alignment and movement rules with S as both prior and short
row, and B as the row supplying X. Match the same occurrence of Y both times.
Additionally require Y to occur in S's training paragraph and be absent from P,
thus identifying a potential stale reference. Require Y to be untouched by S's
transfers and X's paragraph position disjoint from the ones already used in S.
Take the best such exchange by the ordinary [transfer rank](../decisions.md)
from each B and vote on the resulting complete descriptions. Keep the first
supporter in the retained order on ties. Compare this `repair` with S, with the
supplying B and with a one-position displacement of X in P.

## Two independent changes

Now start without S. Take ordered pairs of different donors A and B among those
same 64 pages. Restrict the first donor to its **first** successful transfer X
in short-row order and the second to its **last** transfer Z. This allows an
assembly with exactly two changed intervals. Require the P intervals of X and Z
to be disjoint. Require X absent from both the old and proposed short rows of B
and Z similarly absent from A. No order of X and Z relative to each other in P
is given.

In A find a nonempty unchanged Collection T after X, before the next change. In
B find this same T before Z, after any preceding change. Prefer the longest T,
then the shortest total intervening distance to X and Z, then more agreements in
T's start position relative to Start and End, then earlier positions in A and B.
Take the prefix of A through T and the suffix of B after T. This preserves the
two transfers and the unchanged origin T exactly once at the join. Require X and
Z each to occur exactly once in the result. There is at most one proposal per
ordered pair.

Settle competition between distinct proposals in this order

1. Fewest broken positions as defined for `linked`. Use A for its prefix through
   T, B for the suffix.
2. Most contributing ordered pairs.
3. Better T by the order above, then more total flank agreement in the two
   original transfers.
4. Earlier A, then earlier B in retained order.

For repeated proposals use the contributing pair with the fewest broken
positions, then criteria 3 and 4. Count one vote per ordered pair even though
these votes share pages. They are dependent observations.

Report three progressively narrower choices, always on the full prompt set

- `joined` takes the leading proposal. A complete donor answer can already exist
  elsewhere in the pool.
- `formed` excludes proposals available from **any** retained page as an
  original description, a standard four-flank proposal or an ordinary two-flank
  proposal. This is a stricter local comparison than changing the selected
  answer alone.
- `exclusive` takes the first of the top eight distinct `formed` proposals that
  passes the exhaustive one-source check below. No qualifying result means
  abstention. The eight-proposal bound can miss opportunities. It never limits
  the one-source check.

## Could one source have supplied it after all?

For each proposed answer tested in `exclusive` consider every retained training
page, including the ones with no selected moves. Allow **every** subset of
transfers licensed by the two immediate paragraph flanks under the original
width, absence and disjointness rules, irrespective of priority. The empty
subset retains the entire unmodified row.

Scan that page's original short description and the proposed spelling from
Start. Where their next words agree, matching them is forced because a permitted
exchange has different first Masses. Where they disagree, try every allowed
exchange starting exactly there whose replacement matches the proposed words and
whose three intervals avoid all earlier changes. Recurse on the remaining
positions. Both rows must end simultaneously. Each branch consumes at least one
original Mass, so the search terminates. Reject the proposal if any page admits
such a traversal. This is an exhaustive check **within the stated single-page
rules**. It covers neither arbitrary rewriting nor the later realignments of
[the iterative trial](../again/plan.md).

## Matched controls

Use the very same chosen A, B and join each time. Write both transfers, just the
first, just the last, or neither. Also exchange X and Z with each other. Keep
the two original complete donor proposals and S. Count whether the altered
answer fits through End, whether the two separate transfers are both needed,
which gains disappear when either is removed, and where one or both supplied
words introduce errors. Record disjoint changes in reversed order, changes of
width and changes containing only alphabetic Masses separately for analysis. The
common inventory records whether the target is absent from all training prose,
training short rows and P, even as a substring.

A successful `repair` only demonstrates a correction. A successful `exclusive`
is a stronger statement about construction. Even an exact `exclusive` can repeat
a common phrase, use an isolated punctuation mark to join two date fragments or
use orders that happen to agree with the single chosen description. Require the
same checks on held-out articles before drawing quantitative conclusions.
