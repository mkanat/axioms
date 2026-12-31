# If the same spellings agree, does their placement help?

The [unrestricted comparison](direct.md) changes several kinds of evidence at
once. Can we see whether placement adds anything when sharing spellings cannot
distinguish the alternatives? For each Simple introduction, find all the
ordinary English openings that agree with it on **exactly the same set of
distinct lexical spellings** as the independently identified counterpart. See
whether their placements distinguish the right one. Both spelling sets are
relative to the question. The alternatives can have different unshared words.

This is an evaluation of a controlled choice. Its membership uses a known
counterpart and therefore cannot be used to make unknown matches. The
introduction aligner still counts all proposals and the placements of every
candidate it will need before the scorer sees any pairings.

## Comparable alternatives

Use all the unpaired introductions from training and one other split. Prepare
the same raw 96 positions and the two original visibility conditions for every
article. Use the independent shuffle to identify the active Simple questions
from this additional split without any of their identities. For each such
question, record every original candidate and these observations.

- The set of shared lexical spellings, the number shared, the number having a
  capital on the first use on both sides, the number containing digits, the
  length of the common lexical prefix, and each paragraph's number of original
  and surviving positions. Prefixes stop at the first omitted position.
- Counts of qualifying single words and adjacent pairs, and the greatest rarity
  of any of these shared origins, as in the original vote.
- The greatest number of common spellings with the same displacement of first
  uses, and its analogue after reflection. Also count pairs of distinct common
  spellings having their first uses in the same order, in the same order one
  through four positions apart in **both** articles, and at the same signed
  distance one through four in both articles. For the last, separately reflect
  one article. Any common spelling therefore participates just once at its first
  use, avoiding an advantage for repetitions.

At scoring require at least two shared spellings, one qualifying shared
singleton, and the actual article among the original proposals. Compare each
candidate to the actual article on the following fixed sets of conditions.

1. Equal numbers of distinct shared spellings, common capitals, digits, and
   equal common prefix length. The shared spellings may differ.
2. All of the above and the same shared spellings. This is the main comparison.
   Since at least one shared spelling is a qualifying singleton, every such
   candidate joins the proposal list regardless of the order of its words.
3. As in the main comparison, additionally requiring at least three shared
   spellings, then separately either equal original length (capped at 96), equal
   surviving length, or identical counts and rarity of qualifying origins.
4. The main comparison on separate subsets without exact starting positions,
   sharing six positions, or obvious capitalization or number agreements. Use
   [the original diagnostic groups](direct.md) and show each count.

## What constitutes success

For every measurement ask how many questions have at least one eligible
alternative, how many eligible alternatives there are, and how often the known
article alone has the best measurement. Include ties by giving the correct
article one share among equally good candidates at the top. Also report the mean
over questions of its fraction of pairwise victories, allowing half for ties. At
a complete tie the pairwise score is one half. The top score at a complete tie
depends on the number of alternatives. Report this value as an explicit control.
Every question receives one unit of weight regardless of how many alternatives
it admits.

The primary comparison asks whether the greatest common first-use displacement
beats its reflection using the second set of conditions in the visible
experiment. Interpret the hidden projection independently. Examine the amount of
room for any rule to make a distinction, especially when two names in a copied
phrase are the only matching words. Include the reversed placement comparisons
and length-only controls even when unhelpful. Differences in ultimate subject
identification are evidence about those particular texts. First occurrences may
be a poor proxy for actual uses and the signs of the displacements alone do not
establish meaning.

I chose this experiment after seeing the main calibration and development
scores, with no answers under the controlled conditions yet computed and both
final sets still closed.
