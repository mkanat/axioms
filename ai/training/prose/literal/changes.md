# How far must the alignment change to decide a tie?

The [primary comparison](plan.md) keeps the earliest training site in a tie. The
[Short rules](controls.md#how-to-decide-ties) ask whether dropping the oldest
visible condition admits more support for the same tied replies. This additional
diagnostic was specified during development, after the primary answers had been
written and before the Short answers on the full development corpus were
available. Results from the pilot and the earlier encyclopedia openings were
already known. It introduces no new control and does not affect the two choices
made using development.

## Two replies at the same origin

For each case where Short changed the ordinary choice, keep the old and the new
replies fixed. Compare the first Mass alone for Column and the entire
continuation through six or earlier End for Whole. At the original width `w`
these two replies have exactly equal support. At every shorter width from
`w − 1` through one, count each reply after the corresponding shorter ending of
the prompt. Count occurrences, including repeats within one article. A reply
through an earlier End must still supply End.

Let `k` be the **greatest shorter width where these two counts differ**. At that
width the new count must exceed the old. Two other leading replies might have
remained tied still longer. This is a comparison of the two replies actually
issued. It need not recover the point at which the new reply beat every other
tied alternative.

Run this for One and Three separately. Each comparison uses only positions from
training and the recorded choices. Save the evidence before scoring.

## What to report

For changed choices, separate the following groups.

- Conditions released (`w − k`) and conditions retained (`k`) as one, two, three
  or at least four positions.
- A tie on one occurrence apiece or a tie with repeated votes.
- Whether the two replies had both already gained equally many extra
  observations before their counts diverged.
- A decisive margin of one, two to four or at least five added occurrences.
- Whether the width-one counts favor the same reply, tie or favor the original
  reply. Where `k = 1`, agreement is automatic. Separate this case.
- Whether the **alignment as a whole** had one, two or at least three articles,
  before and at divergence. Two and Three supply these thresholds. This cannot
  identify which pages voted for a particular reply.
- Whether the old reply or the new reply reaches End or both or neither do. For
  Column this asks only about an immediate End.

Present all and overlap-screened counts, signed changes by article, and the
first change per article within each group. Compare Column at the next position
including End. For Whole give both runs of six real tokens and complete
continuations including earlier End. A first change too near the end of its
paragraph remains the first and makes no six-real-token observation. Every
ungrouped total must agree with the corresponding
[primary score changes](reproduce.md#what-to-read).

This diagnostic conditions on the shorter order having changed the answer. Even
when the width-one count favors the original choice, another proposal might have
beaten both of them at width one. The comparison therefore cannot give a score
for a writer that would consult only that broadest alignment.
