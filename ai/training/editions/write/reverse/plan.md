# Can a change of origin tell us when to keep a new word?

This follow-up reuses the [unprompted drafts](../plan.md). We have seen the
primary results from the development split and the aggregate scores of the
unprompted test drafts. These extra comparisons are exploratory. We set the
following rules before running a reverse check on the test split.

A two-way change of origin in a [matrix](../../../../symbols.md) could help tell
apart readings of the same Mass. Suppose that one passage A suggests a new
wording B. At an interval where X in A became Y in B, start again in B. Do we
recover X from Y? We can verify the match ourselves, because we had A to begin
with. That may still tell us very little about whether the change works as
English or preserves the assertion.

## Scope

Use all 30 directions, including punctuation. No target words are supplied. Keep
the same train, development and test books and the same exclusions for the
optional clear subset. Take the first draft of the entire passage from Strong,
one per direction and verse. The [checker](recover.cpp) gets that draft, the
source and the starts and widths of the changes. No authentic reference
rendering is available to it.

Align the training passages anew in the reverse direction. Use the same two
rounds of rediscovered origins. Count whole proposals in this matrix by the
[Strong procedure](../procedure.md). For each forward change separately, require
the reverse proposal to cover exactly Y and produce exactly X, including End if
present. No peeking at X, its length, or the remainder of A to determine this
proposal.

- **Full** starts at Y in the draft, consulting alternating positions forward in
  the draft and backward in A.
- **Draft** reads previous positions in the draft instead of A.
- **Left** uses the same previous text as Full. It stops before the next Mass
  beyond Y in the draft. This gives the checker the right boundary of Y. To
  force the first further column to have no match, the implementation uses a
  value absent from the table.
- **Alone** counts only the observed training exchanges having exactly Y on the
  draft side, with the same two-vote and unique winner requirements. Unlike
  Full, this condition gives the boundary of Y to the decision.

[Reassemble](choose.py) the changes that meet the specified condition, replacing
each rejected Y with the original X. These are checks of one draft. Each
acceptance sees its original neighbors in the draft. We do not run the forward
writer again from the retained changes. Compare with keeping all changes
(Strong) and keeping none (Copy).

## Same size and number of changes

Reversibility could appear to help simply by reducing the number of changes.
Within each passage group all actual proposed changes according to

- both lengths including punctuation and End,
- both lexical counts, and
- how many lexical occurrences in Y have a spelling absent from **all** of A.

Give each control the exact number of changes that Full accepts in each group,
without telling it which to choose. Prefer greatest

1. **Share** of votes for that proposal, then the count of votes, then the
   number of matching columns in the forward decision.
2. **Depth** in columns, then share, then count.
3. **Support** by count, then share, then depth.
4. **Hash** of the row and position alone.
5. **Alone first**, **Draft first** or **Left first**, then the Share order.

Use the same deterministic hash order to break all remaining ties. A group with
no changes, a single change, or uniform approval admits no difference. Keep
these cases in the denominator. Also report the number of unequal outputs.

The main comparison counts how many of the newly written lexical occurrences
appear in the actual target rendering, matching repetitions one for one. This
does not check order or location. Compare Full with Share and Hash. Count total
gains and losses in rows and the number of directions with either sign. Report
complete six-token starts, entire passages, entire **different** passages and
rewrites requiring new lexical Masses separately.

## Can we locate the change?

Use the [scorer](local.py) on the original X and its two flanks of two tokens
each, including Start and End. Shorten each at the boundary if needed, keeping
the boundary as the shortest possible flank. Require each flank to occur just
once in the source and just once in the genuine reference, with space between
them for zero or more positions in that order. Does the reference between these
same flanks read Y, X or neither? Remove End itself from X and Y for this
comparison. This is a selected subset of easily located changes. Source and
target must agree on unusually much. The two flanks alone can be misleading.

Count proposals with and without a decision, exact Y and exact X. Separate
proposals with a new lexical Mass anywhere in Y. On these include two subsets,
those also changing length and those in clear passages. Compare accepted with
rejected proposals under each reverse check.

For Full, among the locatable changes that add a lexical Mass, match one
accepted proposal to one rejected proposal in the same direction. Make three
separate comparisons conditioned on

1. **Votes**, meaning equal counts for the winning proposal and total eligible
   positions, equal column depth and the same change form as above,
2. **Same** exchange X to Y, or
3. **Both**.

Take each side of each group in increasing order of the same hash of row and
starting position. Pair without replacement and drop the longer tail. Count how
often just the accepted Y or just the rejected Y is correct, and report rates of
exact X on both sides. This comparison includes no pairs differing solely by
making a change versus leaving it alone.

## Can readers tell?

Use the [same rubric](../rubric.md) and fresh, masked AI sessions to compare
Full, Share, All and the original reference. Select 64 disjoint verse numbers
each for asv to bsb, its reverse, bbe to ylt, its reverse, dby to web, its
reverse, in that order. Require the following.

- A clear passage with twelve or more source positions and an address outside
  the two original natural reading samples and any previous direction here.
- Full and Share add at least two distinct lexical Masses apiece. Their new
  lexical occurrences differ even ignoring order.
- Select by the first 64 in a [fixed digest order](reading.py). Two separate
  sessions see each unique rendering once. Require agreement on both flow and
  same assertion. Also report each criterion, including register, and agreement
  on all three. Treat asv, dby and ylt as earlier and the others as current.
  This rough distinction omits many peculiarities of individual editions.

This is deliberately a reading of cases in dispute. It does not measure the
typical effect on a passage. The primary paired reading is Full against Share on
flow and preservation of the assertion together.

## Development observations

Over 99,810 development passages Full kept 185,122 of 354,615 changes. The
entire passage matched in 2,129 cases, six more than Strong, but only 378 were
different passages against Strong's 569. Of 170,711 newly supplied lexical
occurrences, Full recovered 84,525 against Share's 86,959 and Hash's 83,220. The
accepted changes did better than the rejected ones in matching a new word or
group of words between unique flanks. Of 2,280 pairs matched on Votes, only the
accepted proposal was right in 545 and only the rejected one in 407. Matching
also on the exchange reduced this to 36 against 33 in 268 pairs. These are the
development observations motivating the controls.
