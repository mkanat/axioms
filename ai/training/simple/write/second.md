# Which voters are saying the same thing?

We ran [the initial design](design.md) on development and calibration. The
earliest unpaired strategy kept copying at an aligned run of two Masses, at an
opening identical so far, or at a single aligned Mass when there was no longer
Simple alignment. On 334,643 calibration openings with six real positions
available, this gave 61,441 exact sixes. Marking source positions and requiring
a majority gave 70,718. Using the same occasions to change but choosing actual
words in those training examples gave 70,596. Applying all the changes suggested
by the [new correspondences](../mobility/) gave 53,853 in a broader combination.
The questions below are motivated by these observations.

The voting comparison here extends
[the paper's distinction between Mass, Position and Mobility](../../../symbols.md#position-vs-mobility).
It is possible for three articles to demonstrate three different movements but
still imply the same written answer on the new text. It is equally possible for
three articles to have the very same displacement but each supply a different
answer.

Keep the central comparison. Extend the controls before choosing the final
writer on the same calibration material.

1. Strengthen the unpaired comparison. At its longest continuous match, ask
   whether **any** Simple training occurrence has the next Mass proposed by
   copying the ordinary source. When it does, try keeping that proposal. Compare
   requiring a greater or equal width of agreement, or permitting a source
   agreement one shorter. Also try preserving an uninterrupted agreement that
   reaches Start unconditionally.
2. Count a proposal for `+k` as a proposal for the Mass at `+k` in **this**
   ordinary article. Merge all votes for that Mass, even from other
   displacements and literal words. Require more than half of the original
   number of occurrences. Votes for positions beyond End cannot elect a Mass and
   remain in that denominator. Compare separately voting for the observed
   literal continuations and requiring a majority among those.
3. If more than one kind of continuation survives in large numbers, try a
   shorter joint alignment. Drop one column at a time until finding a majority
   on the marked votes or running out of possibilities. Retain at least one
   known position in each register and three pages for the joint match.
4. Vote at different origins in the training pairs. Keep the same positions on
   each side but interchange which side is extended first. When the two
   procedures disagree, compare preferring a majority supported on more columns,
   requiring agreement, and accepting the first majority.
5. Inspect the inferred exchanges. Try a change only where the supplied wording
   has no alignment on its last Mass, where the source and target prefer one
   another among observed replacements, or where both conditions hold. Keep
   evidence by the first round in which the change was inferred.
6. A reply can be long, including an exact six, even if no new decision matters
   once the first answer is given. Suppress all further paired decisions while
   continuing with the same unpaired method after one, two or three placements.
   Also try finishing from one chosen training occurrence, or from the ordinary
   position at the new origin.

These extensions follow seeing results on `dev` and `calibrate`. We will keep
the main paired comparison, exposure checks, independently replayed position and
omission counts, and long free answers, regardless of which additional choices
improve the development results.
