# Does changing one distance help outside a paragraph's opening?

The
[paper's alignment of Collections](../../../../symbols.md#alignment-of-collections)
allows additional Masses to occupy an interval. The original
[one-difference comparison](../gap/plan.md) required equal widths. It could
align `P X Q` with `P Y Q`, keeping an earlier part P and a later part Q fixed.
Can it help to let the distance between P and Q change too?

Take all cuts in the [same one-sixty-fourth of whole articles](../follow.md)
used for the extra exposure comparisons. In the small rehearsal use every
article. Examine the visible part of the paragraph only. A previous experiment
considered [an initial Collection](../../opening/plan.md) with its own possible
return. Here both fixed sides can occur anywhere in the paragraph and need no
earlier example of a return.

## Observations

Use P and Q of positive width, with no intervening End on either side. X and Y
are single ordinary Masses. The opening can have an arbitrary earlier portion.

| Name          | Ending of opening | Ending in training            |
| ------------- | ----------------- | ----------------------------- |
| Replace       | P X Q             | P Y Q with X different from Y |
| Prompt longer | P X Q             | P Q                           |
| Source longer | P Q               | P Y Q                         |

The number of **equal positions** in each comparison is K = |P| + |Q|. Require K
larger than W, the width of the longest literal ending of the current opening. Q
always includes the last Mass. If that Mass is unknown to training there can be
no such alignment.

Maximize K separately for each of these groups. Also maximize it for the two
unequal lengths together, and for the union of all three. In a tied union count
each physical training site only once. Each column vote chooses the most common
spelling at the next position. Each whole vote chooses the most common reply of
six words or through an earlier End. In either vote the earliest supporting
training site decides a tie.

## Equal access to training

Try cutoffs m from W+1 to 32, stopping before running out of visible words. Seek
two disjoint Collections of one through three consecutive Masses each in the
last m visible positions. Use the first m at which their least possible combined
number of training occurrences is at most 1,024. Keep K ≥ m for **every**
ballot. The same two lists and the same m then suffice for all three searches.
The [original replacement study](../gap/) allowed the two Collections to include
one additional visible position for the same K. Its larger range of usable
observations is kept separately in the [selected writer](../selection.md).

The nearest mismatch reading backward identifies a canonical position for the
change. Let q be the length of the literal match to this training site. For
Replace it is already the width of Q. For a change of distance, equal neighbors
can leave several possible locations. Suppose one location works with t words
after it. Then t ≤ q ≤ W < K. Between t and q both the shifted and unshifted
positions match. Moving the change to just before these q words therefore
preserves K and resolves the ambiguity. Extend P backward as far as it agrees
with this shift. There is no upper bound on this extension.

Let b be the farthest distance of the nearer Collection from the cut, with
distance one for the last visible Mass. When q ≥ b, the nearer Collection occurs
at its original position. When q < b, the farther Collection lies entirely
before the change. Use that list with its original distance for Replace, one
less for Prompt longer and one more for Source longer. The inequalities divide
all possible sites and prevent a duplicate vote.

## What to compare

The **primary** comparison uses the union of all three against Replace only,
with the same search budget, same vote and same baseline wherever that specific
ballot does not act. Take the
[stronger literal control](../../literal/controls.md) as baseline. At each
horizon keep a vote only under the earlier
[Strict condition](../gap/select.hpp). This requires a unique most common reply
and at least one of the following.

- At least two votes accounting for more than half the surviving sites.
- K ≥ W+3.
- K ≥ W+2 and the direct vote of One is tied or has only one witness.

Use this without any changes of decision between development and test. Count
exact next positions including End and exact six ordinary positions on every
available cut in the sampled articles. Also compare the unfiltered reply of each
source against One on its eligible cuts, and the results of the two fixed
decisions against the existing selected joint writer. For the rehearsal One
stands in for the stronger literal baseline.

Keep the two directions separate. On openings with both a replacement and a
length change, compare their answers at the same K or when one is longer. Where
a single length-change direction alone supplies the winning maximum, check that
the intervening X or Y as well as the nearest P and Q positions are alphabetic
to separate changes involving punctuation. Also count the first changed decision
on each article before examining the remaining length, the author spelling
screens and the screen excluding paragraphs with whole or 32-position overlap.
Record gains, losses and article signs.

Keep the first change between Replace and the union on each article even if a
later opening has more complete evidence. Count nonoverlapping six-position
answer intervals starting after visible positions 1, 7, 13 and so on. Also
isolate author replies never observed immediately after the longest literal
ending. For real replies at k positions this last check is equivalent to the
literal width after k more author words being smaller than W+k. These screens
cannot change any writing decision.

The study follows the development comparison of several fixed-width choices. Its
decisions do not feed the selected writer or any other study.
