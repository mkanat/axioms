# How far can the opening move?

The [paper](../../../symbols.md#alignment-of-collections) lets a Collection span
the whole article. A word in an ordinary English introduction might be absent
from the corresponding Simple English introduction, yet have a place farther
from Start in the same account. Some complete Collections may even survive
there. We can ask which agreements keep both their order and their spacing when
we move to that larger unit.

This plan follows the source audit, including aggregate overlap counts on
training, calibration and development. No reserve or test Simple text has been
released. The page correspondences come from the [pairing plan](plan.md). Use
the [two cohorts](plan.md#data-available-to-the-writer) separately. Use
calibration and development for implementation checks. Report the original test
and the additional reservation separately. This diagnostic needs no training
examples, dictionary, supplied titles or categories.

## Remove the advantage of having more words to choose from

For each ordinary introduction, try these three sources.

- **Lead** gives the Simple introduction of its paired page.
- **Full** adds the later rows of that same Simple article.
- **Swap** keeps the exact same Simple introduction and adds the later rows of
  another Simple article. None of the other page’s introduction is supplied.

Within each split and cohort, order the Simple pages by number of later tokens,
then by number of later rows, length of opening and file ordinal. Pair adjacent
pages and swap their later rows. When the number is odd, cycle the last three
forward by one in this order. Every actual continuation of an article appears
once in each enlarged condition. Pages with no later rows remain in the
denominator. This comparison holds the total additional text fixed and keeps the
amount offered to most individual pages similar. A later row may be a heading,
list fragment or quotation.

Use every page for the main comparison. Report a second comparison retaining
only complete swaps or cycles in which **all** pages pass the duplicate screen,
lack the Simple disambiguation flag, have no Simple lead identical to an old
ordinary training lead, and have neither opening wholly contained in the other.
This preserves the same supply of later text in both arms. Count exact agreement
after case folding, including punctuation. Preserve the original order of every
row.

## Which Masses have a place?

Give each occurrence in the ordinary introduction at most one place in the
source, and each source position to at most one occurrence. Count the largest
possible number of matches with identical Masses.

1. Allow any order of the matched positions. This uses just the smaller
   multiplicity of each Mass across the two sides.
2. Require the matched positions to increase on both sides. Gaps may be any
   width. The ordered positions may continue into later paragraphs. Compute the
   maximum by checking all order-preserving alignments, retaining only the best
   count at each pair of prefix boundaries.

Report both counts relative to all target positions and the number of complete
target openings covered. The primary contrast is the **ordered** share for Full
minus Swap. An alignment could use different occurrences of the same word in
very different senses. The calculations see the entire target. They describe
what can be copied under the stated restrictions.

## Do two known positions settle the next six?

Now look at each position in the ordinary introduction with two preceding tokens
and six real tokens left including that position. Use only those two preceding
tokens as a Collection and align it to **all** its occurrences in a source. An
occurrence supplies its next six tokens, without crossing the end of a row.
Nothing is issued if the Collection never appears, if any occurrence has fewer
than six tokens left, or if two occurrences give different answers. Otherwise
the single shared answer is available from the source alone. Do this
independently in each of the three conditions.

Use the actual continuation only for the following checks. Count positions where
the six occur somewhere in a single source row, where they occur directly after
the two known tokens, where there is a unique answer, and where this answer is
correct. The primary continuation contrast is the number of correct answers for
Full minus Swap, divided by **all** eligible positions. Also report accuracy
when an answer is available and gains and losses from Lead to Full. An answer is
always copied in this test. Extra evidence may remove an answer by exhibiting a
second possible continuation.

Keep the page as the unit of comparison. Alongside position counts, report wins,
ties and losses for Full against Swap by whole swap or cycle, comparing the
summed number correct and summed ordered matches separately. Overlapping
positions and pages supplying rows to one another are dependent. These are
finite-corpus counts. A correct continuation alone does not establish that the
two accounts make the same claim.
