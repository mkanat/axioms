# Two possible assignments

Take two naturally observed `(Y, z)` at the same signed distance. Each Y appears
in the published three-round correspondence table for this edition. Keep only
distinct Y and distinct alphabetic z. Look for the first instance of each tuple
within an evaluation file. The order of comparison comes from the physical
position in that file, the signed distance and the width. Ties with the same
ending position and width identify the same phrase. Count occurrences of z
across both training collections, requiring at least eight. Group by signed
distance, Y width and floor of the base-two logarithm of this count. Shuffle
physical positions in each group and work along adjacent pairs. There is no
second attempt to replace a discarded or leftover case.

Y on the left of a next-position question is at distance +1 from z by our
convention of measuring outwards **from Y**. On the other side, distance -1 asks
for z immediately to the left of Y. Distances ±2 and ±3 allow arbitrary
intervening words within a paragraph. Reject a pair if any of the four possible
placements was ever observed at that distance in either training collection, or
an occupant appears in either Y.

Conceal the actual assignments with separate equal-chance exchanges and give the
chooser the two Y phrases, two words, and signed distance. It gets no other
words from those pages. The alternatives are the two possible assignments of
those words to those phrases. For each assignment the chooser counts which
placements have at least one supporting witness. For Y's partner X a witness is
an observation of z in the requested position around X in the other edition. It
can come from **any** training page. The score of an assignment is an integer
from zero to two. A higher count wins. Keep ties unresolved, awarding them half
credit when reporting accuracy.

## Comparisons

- Admit X in the first round only, through round two and through round three.
  Use exactly the same questions. Report the subset for which each Y already had
  a first-round partner separately. Repeat after discarding discovery pages,
  then after discarding all donors whose paired training text contains Y.
- Try the opposite sign, one position farther on the same side, any of the other
  five signed positions, and all six signed positions regardless of sign or
  distance. Also use each of these alternatives around Y itself in both
  editions. These comparisons can recover topic or local word order even when
  exact positions fail.
- Rotate X within widths, round and power-of-two support bands. Also try the
  first-round weaker threshold of two examples and the tables produced by
  learning with a displaced or swapped origin. Record the number of clear and
  tied choices, and paired transitions between trials.
- Report the concentration of questions by articles and Y. Separately keep just
  the earliest sampled question per Y and just the earliest per page, removing
  both the repeated and other member of such a question. Check the
  [overlap screen](../../../corpus/simple/plan.md#overlap-and-rivals) and the
  stricter screen on both source pages. A further diagnostic omits any pair with
  either z contained in any X for either Y.

This tests placing words which are already offered. There is no direct test of
which word a writer would suggest when the choices are unavailable. All choices
are scored against what the article authors wrote. The other assignment can
sometimes make sense as well. Frequent and repeated templates can make many
seemingly different questions related.
