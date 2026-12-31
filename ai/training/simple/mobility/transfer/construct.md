# Constructing six positions from several origins

The [paper](../../../../symbols.md#4-combining-the-matrices) asks which observed
placements agree when we change origins. The calibration tests so far looked at
one earlier origin or required all unchanged letters in one training passage.
When we tried resolving literal ties, counting sites after Y was a strong
alternative. Can other origins contribute? This is an additional construction
after calibration. Keep every earlier result separate.

## How to construct a continuation

Use all the
[eligible openings with literal ties](refine.md#open-continuations-on-a-tied-first-column).
Selection depends only on the visible opening. For other openings the writer
still gives the original Literal answer.

For the first new word take the same tied alternatives. For any subsequent word,
align on the longest continuous ending supported by at least two training
articles, counting the two editions of the same article only once for this
screen. If there is no such ending, take the longest available. Call the chosen
ending width W. Consider all next words with the most observations after that
ending. Keep End as a choice. This is an experiment in repeated alignment. If we
always required the widest possible match, each step could only narrow the
previous set of donors. Requiring two articles allows a shorter alignment after
the first vote, so six positions can make a new Collection.

1. Begin by breaking ties by the number of observations after Y in either
   edition, then first literal site in the requested edition and file order. Use
   the longest Y from the published table at the end of W, or the last token if
   none is present. Also try just the original ordering and keep the original
   six-position Literal writer as a separate comparison.
2. For each tied Mass inspect the **four** preceding origins just beyond W, at
   distances W + 1 through W + 4, up to a maximum distance of twelve or the left
   edge of the opening. Origins inside W would agree with every candidate by
   construction. Count how many of those additional origins have a witness in
   either edition at the required signed distance. The witnesses can come from
   different texts. Prefer the candidate satisfying the most, using the first
   rule above if several have the same support. Compare just the nearest
   additional origin, wrong sign and one position farther. End can appear only
   after the origin.
3. Try resolving further disagreements by counting how many additional missing
   placements a partner of that origin supplies in the other edition. Use each
   earlier token B as a single origin, permitting a multiword X in its place.
   Measure distance from the nearer edge of X. Count a token position once even
   if many partners supply it. Prefer more literal placements first, then more
   supplied by partners, then the original rule with Y. Compare the three
   cumulative rounds, a changed sign for X only, the displaced learning rule,
   and rotated partners. Also try giving positions supplied by X equal standing
   with literal observations.
4. Repeat the same decisions at the new visible edge, using only what was
   written in that trial. Stop at End or after six positions. Keep the original
   answer hidden until each six-position decision is recorded.

The main comparison here asks for the next Mass on all eligible Simple openings,
then for the number of consecutive correct positions through six or earlier End.
Compare multiple literal origins with the Y rule, three rounds with multiple
literal origins, and three rounds with one. Show gains, losses, article
concentration and the stricter overlap screen. Count how many six-token answers
never appeared in either training collection and how many of those matched the
authors. Exact agreement can increase at the first position while decreasing
across six. A new combination of observed letters could also be poor English.
