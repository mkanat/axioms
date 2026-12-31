# Changing the origin after a move

This is a narrower, reciprocal experiment using the
[main movement study](../plan.md). The paper's
[change of origin](../../../../symbols.md#3-changing-the-origin) suggests a way
to check a proposal. A new neighbor may need to change as well. Let the
movements tell us which Masses to compare elsewhere.

This protocol was developed with access to development pages and full training.
In particular, the opening and return checks below were motivated by errors and
collisions in development. All alternatives are fixed before the two test
releases. Each check uses **only ordinary 2023 openings for the additional
positional evidence**. No page titles, parts of speech, pronunciation rules,
editorial link spans or targets enter a decision.

## Discover the question

Look at observations where `A X Y` changed to `B Y X` and A and B each occupy
one column. When the predecessor stays fixed, a plain `X Y` to `Y X` crossing
with a visible predecessor provides an example with A = B. Take the most
widespread change of A into a different B by number of distinct pages, breaking
ties by first observation. Among changes of that pair choose the three leading
first Masses of X other than A and B by the same criterion. Retain each X
beginning that way if X moved on three or more pages from A to either A or B.

On training openings this identified `a` and `an` and the first words `former`,
`retired` and `professional`. X can contain several words, including
`former professional`. None of these spellings is an input constant.

At each possible A in the old paragraph, find such an X and a subsequent Y with
the same sequence of visible forms as a previous partner of X. Apply the
[main case and spelling rule](../plan.md). Require either the same Y or two
different occupants of that shape in the earlier movements. Reject equal X and Y
first words. Require the bounded old interval once and both bounded alternatives
absent in the original. Prefer longer X, then a previously seen Y with X, more
matching exterior positions contiguous with the interval (up to two per side),
more observations with that many, more observations in the same form, then
shorter Y. The observed order breaks ties. Issue one change per qualifying A.
Check the unchanged source and the two alternative orders with the main
two-token flanks. Report all offers and first by page and by X,Y pair.

This deliberately tests how to realize a movement separately from whether one
should attempt it. Ask first how many of the suggestions actually occur. Where
exactly one of the two alternative orders is present, ask whether we chose the
right preceding Mass. Supply the same answer even where neither appears. Keep
whole-paragraph agreement and unchanged local passages visible in both cases.

## Recenter on the new neighbor

Hold aside every training opening with any detected crossing. Of the rest,
exclude openings containing any of the three leading first Masses of X. On those
remaining pages, count each case-folded word W a page at a time. For each of A
and B record occurrences at −1, +1 and −2 relative to W. Keep the competing
forms themselves case-sensitive. Use the first word of Y as W when proposing
`A Y X` or `B Y X`.

- `common` takes the larger sum over all direct, −1 observations, with ties
  going to A. These are page totals per W and alternative.
- `direct` takes the larger −1 count for W. `mirror` and `older` use +1 and −2
  respectively. Ties fall back to `common`.
- `front` consults only other folded spellings. Each spelling with a direct
  preference votes once. Starting at four initial letters or the longest
  available run up to four, shorten until at least three other spellings agree
  on the prefix and there is a strict majority. Omit W's vote at every width.
  Fall back to `common`. Compare one initial letter (`initial`) and the same
  process from the end (`end`).
- `combined` uses the direct majority, then `front` on an exact tie including
  the wholly unseen case.
- Compare retaining A, always changing to B, a majority over the movement
  observations with this X and Y form (`movement`), and a majority with both
  exact moving strings (`pair`). A tie in `pair` falls back to `movement`, a tie
  there to A.

As a separate check, publish a table for every distinct alphabetic word in the
old held-out paragraphs without using its positions. Only then score the lookup
wherever A or B naturally occurs immediately before that word. Count all uses
and just the first use of each folded spelling. Split out those without any −1
evidence, and those absent from the complete training vocabularies. This
measures which Mass naturally precedes W. It supplies no evidence by itself
about whether to move W.

## Where does Y end?

Limit the boundary study to proposals with Y at most five tokens long. Permit
alternative widths from one to five up to the actual paragraph end. Hold X, its
start, and the selected neighbor fixed. Make all choices before opening
evaluation labels. We use two independent forecasts.

- In held-out **2023 openings**, the target is the observed movement in 2026.
  Check every width independently, requiring a unique bounded old source and
  absence of the bounded proposal in the old text. A hit requires the new
  bounded output to appear with the selected neighbor. Report exact
  whole-paragraph versions. Also give the conditional number of correct widths
  when either neighbor would have succeeded somewhere in this range. That subset
  is determined only in scoring.
- In held-out **2026 prose**, a second writer sees just the plain paragraphs
  from the [link study](../../../corpus/links/README.md). Issue predictions
  without knowing which are linked, then ask whether a link starting at Y ends
  at the predicted position. Widths beyond five count as missed. Also report
  whether the predicted right edge cuts any link, whether it cuts a link
  starting at Y and whether it overruns that link. Give the first instance per
  linked phrase and page, results excluding the three most common first Masses,
  and a subset where one starting Mass is shared across multiple link widths and
  multiple targets. The editorial decision to link a passage or attach it to a
  target can vary. This is evidence about one possible extent of a Collection
  representing a referent. It cannot establish the correct word order.

For each pair of adjacent Masses along a possible Y, count exact-case
occurrences in the independent 2023 openings. A boundary may be crossed when the
pair occurs at least three times and it accounts for a strict majority of
occurrences of the indicated member. Stop at the first unaccepted boundary. Try
the left member, the right, both, either, and either in reversed order. Repeat
with both columns tied to the chosen preceding Mass (`relative`), or to the
opposite Mass (`other`). In those two checks either member can carry the
majority. The first position of Y is at +1 from the preceding Mass, and each
later column is measured from the same origin. Also allow either the
unrestricted pair or the positioned pair at each boundary (`expanded`,
`other_expanded`).

Compare a single word, the width proposed from actual crossings (`learned`), and
the uninterrupted run of initial capitals (`capitals`), always taking at least
the first word. In `cap_relative` and `cap_other` take the larger of the two
indicated widths.

### From a repeated position to a candidate referent

Return to the observed crossings. Which Masses precede A immediately on at least
three different training pages in these examples? Training yields `is` and
`was`. They supply another possible anchor. Take an independent 2023 opening. If
a sequence of at least two words begins at +1 or +2 from Start and ends
immediately before one of these anchors, it may itself name something. Search
for each proposed Y this way.

- `opening` uses only the start position. `framed` also requires that final
  anchor.
- `related` requires both anchors, but allows the last word alone to differ. The
  two last words must be identical or alphabetic with the shorter a prefix of
  the longer and at least four letters long.
- Each choice uses the longest supported width or one when there is no evidence.
  `cap_framed` and `cap_related` take the larger of that width and the
  initial-capital run.

The main comparison for **link extent** is `cap_related` against `capitals`,
with `framed` and `cap_framed` separating the contribution of spelling. The main
comparison for **actual movement** is `cap_related` against `learned`. A longer
referent might help find link extents while making a proposed order worse.

### Return from the candidate referent to X

The last check addresses that possible conflict. Call the two candidates
`learned` and `cap_related`. The resulting strings have the form `A Y X Z` or
`B Y X Z`. The change in Y's width also changes the Z immediately after X.

Keep training openings without detected crossings that contain one of the three
first Masses of X. These were excluded from the previous checks. Here, count
literal occurrences of X immediately followed by the proposed two-word Z. Choose
the second candidate only when its count is strictly larger (`next_pair`). Where
either Z would extend beyond the paragraph, keep `learned`. Compare the same
procedure with one following word, the preceding two words instead, and Z alone
in the earlier openings without those X beginnings. Also try switching only from
zero to positive evidence (`only_witness`) and switching by larger X,Z count
divided by the Z-alone count (`relative_pair`), retaining `learned` if either
divisor is zero. Count occurrences without crossing paragraph boundaries.

Retain both agreement and conflict cases. The principal return check asks
whether `next_pair` recovers movements missed by `cap_related` and whether it
keeps any link-width gains. A victory over the longer proposal alone could come
entirely from returning to `learned`. Compare with each parent proposal and with
both reversed and absent X.

The programs compute only cells needed by the prompts. Other prompts can
increase this work but cannot change a cell, its denominator or the resulting
decision. There is no subsequent update from scored passages.
