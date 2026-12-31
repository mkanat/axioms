# Same Masses, different short orders

[Similarity from Symbols](../../../symbols.md) suggests testing when a
Collection can move, and using several origins. We have
[paired rows from one article](../../corpus/descriptions/files.md). A paragraph
might give offices in one order while its description uses the opposite order.
Do positions observed in paragraphs tell us how to order a short row?

This plan follows preparation and inspection of development counts, including a
few paragraphs with descriptions. No ordering rule here has been scored on an
English corpus. The separate construction study is
[writing the actual description](../write/plan.md) without the aid below.

## Given

For every complete pair whose short description contains **two to seven tokens**
and at least two different Masses, supply the entire **multiset** of short
tokens. Include punctuation and duplicates. Fold case as in the common
comparison. Use lexicographically sorted tokens throughout, never introducing a
word in original order in the question. The length limit permits testing every
different order exactly.

Also give the writer positions of those Masses in the first paragraph. One
record per supplied token gives its first and last literal occurrence, or two
zeros for absence. A unique occurrence has equal positive endpoints. Any other
word of the paragraph is hidden. These positions reveal direction, whether the
closest occurrences on opposite sides touch, and whether both orders are
observed. No title, category, page key or order label can guide the writer. A
variant sees only the multiset.

## Training

Use all complete training pairs, with no short length limit at training. Count
consecutive pairs and triples in the short text, including Start and End. Retain
the number of observations in the same order for an entire short row. For each
distinct pair of Masses A and B also tally the _direction_ of their positions in
that row. Give one vote per article to A before B if every A precedes every B,
and vice versa. Mixed short-row evidence supplies no directional vote. Positions
in the long row distinguish eight observations.

- Neither Mass present, just A present or just B present.
- All A before all B with the nearest two positions touching or separated.
- All B before all A with the nearest two positions touching or separated.
- Neither direction unique when both are present.

For example, A at 2 and 4 and B at 3 implies mixed order. A at 2 and 4 and B at
5 and 8 gives the first direction and touching. The **joint** question restricts
the short-row decision to articles with the same one of these observations as
the supplied paragraph. A strict majority gives the preferred direction. Ties or
no examples use the majority over all short rows for A and B. With no majority
there, neither order wins this comparison. This is evidence about the observed
Mobility of two Masses between rows. The reader already knows which words it
wants, and this test cannot show whether it inferred their Meaning.

## Choosing an order

For each permutation, keep the following evidence in order of priority.

1. The number of consecutive triples known from training, then the number of
   adjacent pairs known. Include Start and End. Occurrences count separately.
2. The number of pairs of positions agreeing with a preferred direction. Ignore
   comparisons between identical spellings. The basic comparison uses all short
   observations. Joint considers the supplied paragraph.
3. The number of observations of the complete row.
4. The training counts for the consecutive triples, sorted weakest to strongest.
   Prefer larger counts at the first difference. Repeat with adjacent pairs.
   This follows the [earlier ordering comparison](../../ordering/) using raw
   counts.

The primary comparison changes only step 2. We also preserve controls dropping
that step, using the supplied paragraph's own direction, folding together both
source directions, preserving the sign alone, reversing the paragraph or
deciding pair directions before counting observed triples. A stronger literal
control tries the number of whole observations first. Tie credit is shared
equally among all best distinct strings. Keep a second literal answer from the
alphabetically earliest winner, as well as the number of ties. The chance rate
for each bag is one divided by its count of orders.

**Primary sample.** Compare exact order recovery for Joint and the short
baseline on the pages whose entire bag never occurred as a complete training
description. This condition is checked only at scoring. Also report all pages,
known bags with new orders, alphabetic-only text, repeated Masses, lengths,
opportunities where all words occur in the paragraph, and a distinct-bag
comparison to expose repeated formulas. Preserve improvements and losses on the
same requests. Look for cases where transfer beats simply following the source
order. Separate refinements based on development from this plan.

## Same words, two sources

Only 25 complete development bags occur in more than one order. For power we
therefore add a separate contrast on the training split. Reserve every fifth
training ordinal starting at zero. This is a local withholding exercise. The
earlier corpus diagnostics and other experiments had access to training. Exclude
all occurrences of any known entity repeated within training from this contrast
and its teaching rows. For each eligible reserved bag with different orders
choose its first example, then the earliest example with a different short
order. Keep at most one such pair per bag. Two matching paragraphs, if present,
can show a genuine limit.

Run ordinary open ordering with that bag given to both paragraphs. Separately
give both possible observed short orders, in sorted order, for each of the same
two paragraphs. Compare each order with its rival under the same rule. A reader
using only the bag cannot distinguish the two requests and gets half the credit
on this last exercise. Count net preference for the recorded assignment over
swapping the two sources. Include ties and agreement with both, one or neither
observed open order. Check the smaller pairs available in development and shared
test as well.

We will exclude the reserve during development of all choices for this contrast.
Inspect it only after freezing them. The regular held-out test also uses all
training, including the reserve. The arithmetic split is distinct from the
common held-out article split. It is a diagnostic with the multiset held fixed,
and its deliberately selected cases give no estimate for a random paragraph.

## Checks

Use invented examples, including multiple occurrences and absent Masses.
Independently enumerate a sample, reconstructing position signatures and
training votes. Test the effect of changing the target word order before sorting
and check that no unseen order influences the request. Keep responses separate
from the target reader. Record all final selections before opening the shared
test and the supplemental contrast.
