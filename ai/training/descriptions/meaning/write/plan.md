# Writing at a new origin

The [lexicon](../discovery.md) asks if positions suggest a pair of different
expressions X and Y. This experiment asks whether the _consequences_ of
accepting that pair will help construct new text. All questions start from
natural first paragraphs P and aim at their paired short descriptions D. Article
pairing is an input. Neither a title field nor a list of permitted answers is
available. The several uses of the same pair below distinguish learning a
partner, locating another Mass, writing a whole reply and stopping.

The [paper](../../../../symbols.md#a-recursive-process-for-learning) suggests
going from Mass through Mobility to Meaning, and then back through Mobility.
This file specifies one implementation. The cutoffs, ordering of ties and
several possible transports of a position are experimental choices. They are
open to comparison. Nothing in the work requires that a partner be a synonym.

## What can transfer?

Suppose the evidence earlier elected **Stone Bay** in paragraphs and **Stonian**
in short descriptions. Suppose that X in P was often at +2 and Y in D at −1 from
some common Mass. This is a displacement involving the exact positions in each
row, irrespective of what was between them in the original examples.

| Earlier paragraph              | Earlier description |
| ------------------------------ | ------------------- |
| the guide from Stone Bay today | Stonian guide       |
| the mason from Stone Bay today | Stonian mason       |

Take a new paragraph with an unknown word.

> the Queld from Stone Bay today

Three ideas can make distinct predictions.

1. **Reverse the observed displacement.** Find a Mass two places before Stone
   Bay, giving Queld. If the description places Stonian immediately before the
   Mass, try Stonian Queld.
2. **Use the learned pair as an origin for new observations.** Align the two
   earlier paragraphs on Stone Bay. Align their descriptions on Stonian. An
   additional agreement in Mass occurred at −2 in each paragraph and +1 in each
   description. In the new article, carry Queld from that first position to the
   second. This can construct a description of several words in one operation,
   including End, without asking the reader for its length.
3. **Move between origins.** Change the new paragraph to "the Queld from Hill
   today" and suppose that Hill and Hilic were elected earlier but have no
   examples among the two earlier article pairs. The outside positions agree
   even as Hill replaces Stone Bay. Try Hilic in the position of Stonian, then
   realign on this change to try Queld.

The [executable examples](test_write.py) include each case, a pair of
non-identical intervals predicting each other's position, replies after a
supplied prefix, and occasions on which no move is permitted.

## Inputs, order and limits

As in [discovery](../discovery.md), X and Y can each have one through three
words. They need no letters in common. Ask about X only if it is unique in the
current paragraph, with all the words of Y absent there. The original discovery
used X with all its words absent in the short description. That property cannot
be assumed on a new question. The paragraph can have other roles as well.

Use the reciprocal fraction election after the two additional alignments unless
a comparison explicitly specifies another inventory. Require the number of
articles at the chosen displacement divided by the sum of articles with X and
articles with Y to reach a fixed minimum. This restricts the experiments on full
replies to partnerships that show up reasonably often relative to their two
opportunities. The bound is also practical for searches over high-frequency
spellings. Plan to compare 1/32 and 1/128 in development. The common blind
writing comparison will take the more restrictive group if it offers at least
1,000 answers with paired descriptions and 200 disagreements with the unchanged
writer on development. Otherwise take the wider group. Keep the other group's
results separately.

The first four fifths of training articles supplied all partnerships, including
the direct or changed inventory for every comparison. For methods needing
examples, use the remaining training fifth R. This is the same R where we
measured occurrence and position of the partnership after fixing its inventory.
Subsequent tests of writing are on other articles. No part of the common test is
required to issue the inventory or prepare examples. The rehearsal divides
development into the earlier four groups, with the final fifth split again by
ordinal into remainders 4 for examples and 9 for prompts modulo ten. Any choice
of how to write must precede test issue and scoring.

Use all supplied paragraphs in order for whole descriptions. For continuation,
take each paragraph and the supplied opening of its short description. Select
only answers that match the entire supplied opening, and issue _only_ the
remainder, including the decision to stop. Each prompt stands alone. The current
request reveals neither future words nor their number. The separate continuation
run must follow issue of the whole replies.

## Displacement alone

[Compose](compose.cpp) from the paragraph and the elected partnership alone.
Seek a unique alphabetic Mass of at least two letters at the indicated offset
from X, measured from the nearer end. Place Y before or after this Mass at the
elected signed displacement. For the simple construction, use only those two
blocks. Complete replies imply a stop after the blocks. Try the opposite order,
copy X instead of Y, and where possible try a Mass the same distance from the
other end of X. Keep separate results using the direct election alone or the
choices using total joint frequency.

A second question asks whether the location can be filled by _another elected
pair_, allowing both intervals to change. Look for X′ with its nearest end at
the indicated location. Try its partner Y′ instead of copying Masses. Inspect
whether the two Y displacements agree on the order and whether both X
displacements agree on distance and order. Compare leaving X′ unchanged. For two
eligible first pairs prefer the larger fraction, more earlier articles, greater
X width, earlier X, then longer Y. Repeat for the second pair where needed.
Preserve all eligible placements for an audit of choices.

## Reusing the same partnership

[Observe](observe.cpp) exact placements on training group R. Use descriptions of
at most 32 positions. Require unique X and Y in their respective rows and each
interval's Masses individually absent from the opposite row. Retain the whole
description including the position of its End and the eight prose positions on
each side of X. For every alphabetic word in the description outside Y also
present uniquely in the paragraph within those eight positions, mark its signed
offset from the nearest end of X.

Given a new paragraph, align its X with each example's X. Count consecutive
equal positions on either side, with Start and End each counting once when
reached. Rank first by the sum on both sides, then by the smaller side. For the
marked positions in an example, read the Mass at the same signed offset in the
new paragraph. When that position exists and the new Mass is alphabetic, use it.
Otherwise preserve the old word. This is the most permissive move. Reject any
answer not beginning with the supplied prefix before choosing how much agreement
is possible.

At the strongest alignment, [count](tally.hpp) votes for each whole description.
Words that can move are represented in the vote by their signed offset, even if
two examples used different words for the same position. Choose the most
recurring whole description and resolve ties by earliest example article. Every
example article can count at most once per role. [Compare](select.hpp) across
partnerships by alignment, then by the discovery fraction, then by votes for the
answer, articles supporting the partnership, X width, earlier X, earlier donor
and finally first encountered.

These are the comparisons with this writer.

| Variant                                      | What changes                                                                                                              |
| -------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------- |
| direct, twice                                | Stop after literal alignments, or after the first realignment                                                             |
| joined, anywhere, ordered, oneway, five, two | Earlier election as named in [the protocol](../discovery.md)                                                              |
| raw                                          | Keep and count original whole replies throughout, with their own opening checked                                          |
| fixed                                        | Use exactly the main choice of example but copy its remaining words                                                       |
| copy                                         | Put X back in the place of Y if the prefix has not reached it                                                             |
| opposite                                     | For actual edits try the Mass on the other side, at equal distance, where possible                                        |
| flexible                                     | When measuring agreement continue through valid changed positions without counting them                                   |
| unplaced                                     | Equal rank for every example regardless of outside contacts                                                               |
| after                                        | Count the finished texts instead of signed positions                                                                      |
| varying                                      | Allow movement only with different prior spellings for every position that would change among voters for the chosen reply |
| placing                                      | Restrict the choices to changes with that variation                                                                       |
| substantial                                  | Fraction of at least 1/32 for choices even in the wider run                                                               |
| repeat                                       | Two or more examples voting for the reply at the strongest alignment                                                      |
| decided                                      | At least one contact and a sole highest vote                                                                              |

In the fixed, copy, opposite and varying checks, hold the primary choice fixed
before intervening in the reply. These diagnose what a particular change
achieved. The raw writer chooses its own answer independently. Its difference
from the main writer also measures how a change to the answer could change which
example and which partnership is chosen in the first place.

## Changing partnerships

[Compare](cross.hpp) X with X′ from an example, requiring **no shared Mass**
between these two intervals, and likewise between Y and Y′. Require outside
agreement on both sides of X and at least three contacts in total. Permit
different widths. Substitute Y for Y′, move other positions as above and require
the supplied opening. Within ties for outside agreement, count one observation
per example article. Take the donor with stronger fraction, more articles, wider
X′ then Y′, earlier positions then the pair in ID order. Tally and choose across
eligible X and Y as before.

Record choices when X and Y have _no_ same-partnership examples in R, when
widths change, when widths stay fixed, and when the reply has repeated support.
Try the same requirement for contacts while keeping the original partnership,
and compare with the direct and joint-frequency inventories. Try an ordinary
unchanged writer over the same contacts with the original prefix requirement.
Also hold the primary example fixed while retaining Y′, using X, preserving all
other words or preserving the entire example. Once a prefix includes part of the
replacement, keep the main reply for checks that would replace that interval.

## What to measure

Count every supplied prompt, excluding only missing short descriptions from word
comparisons. Report coverage, exact answers through End, first decisions
including End, nonterminal next words, stopping, exact replies where the
reference description did not occur in earlier short descriptions and
[paired gains and losses](score.py). Count an abstention as no successful
recovery. Keep differences on common issued questions apart from ones caused by
coverage. Do not treat different prefixes or repetitions of an earlier
description as independent observations of how well someone writes.

The main whole-writing comparison is with the raw writer on the same pages.
Compare movement with the fixed example and examine proposed words at their
actual signed positions. Check whether learned Y occurs at the proposed site,
especially for pairs sharing no run of three letters and changes first elected
after realignment. For different partnerships compare the proposal with keeping
Y′ and with putting X in that position. Keep examples that are never asked for
or provide no reply visible as limits on coverage. Repeated descriptions,
inferred near-equivalents and faithful restatements can all behave differently
under exact scoring. An independent reading study covers the main writer and raw
writer.
