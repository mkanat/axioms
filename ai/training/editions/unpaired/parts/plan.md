# If only some of the passages correspond

How much can the writer learn if most of the proposed counterparts have no
reason to be in its other collection? We vary the overlap of two inventories of
English passages. We give the writer only pairs the procedure finds, except in
the named controls.

## Main comparison

Replace a quarter of one collection with passages that have an editorial
counterpart in the other. Compare this with no common addresses. Keep the number
of passages on each side fixed. Use the second round of discovery and the Strong
writer in both cases. On the reserved books, how many **exact six-position
continuations** does this change gain and lose? Count after every nonempty
opening with at least six tokens remaining, including punctuation. The reference
is a particular rendering of a passage. Many other answers could be coherent
English.

Use both writing directions and both complementary halves of training. Pair the
trials by which half of the **first** edition entered discovery. Add raw counts,
including repeated opportunities to answer the same question from different
training material. Count the sign of the net change within each book after
summing directions and halves. Openings in a passage overlap, directions share
addresses and the two halves reuse questions. These counts do not represent
independent trials.

The pilot uses the original Bible in Basic English and Young's Literal
Translation, with development books for writing. Use the two new editions only
after the shared freeze, with the same training and test book partitions as the
[original six](../../../corpus/editions/README.md). Use only the new editions'
retained rows for training. In both stages the comparison uses one assignment of
training addresses.

## Selecting the collections

[Draw the masks](design.py) without reading the wording. In the within-book
comparison, retain a multiple of eight addresses, dropping the last zero to
seven in SHA-256 order of `parts-keep BOOK CHAPTER VERSE`. Order the remainder
by book code, then by the digest with `parts-draw` in place of `parts-keep`. Use
single spaces and decimal numbers without leading zeros. Read the list in groups
of eight, continuing across book boundaries.

For half A the first edition contributes positions 1, 3, 5 and 7 of every group.
The second edition first contributes 2, 4, 6 and 8. For each additional quarter
of overlap, replace the next even position with the preceding odd one. For half
B use the complement of each selection. Thus the two halves together always see
each retained rendering exactly once. At zero overlap they can still see
neighboring verses or different accounts of the same events.

Also repeat the endpoints using [whole books](../../discover/book_halves.py).
Keep the related families there together, placing the largest remaining family
on the smaller side. Both editions supply either the same books or opposite
books, in each of two orientations. This comparison uses every row. The two
sides can differ slightly in size and the available words can vary with the
books.

## Discovering and using pairs

Case-fold all tokens, retaining punctuation. Sort the complete passages
independently on each side. Pass only these two files to
[discovery](../align/run.py). The procedure uses the alphabetic projection. It
looks for unique reciprocal best alignments with two distinct uncommon origins
on each side. The first pass aligns identical Masses in order. Different words
can then become additional origins if they repeatedly stand at equal distances
from an aligned interval's left or right edges and pick one another uniquely.
Repeat the search with those extra origins for `second`, then repeat the
learning and search for `third`. These are proposals for correspondences based
on observed Mobility, in the sense of the [paper](../../../../symbols.md). Their
success need not establish a dictionary meaning.

[Check each proposal](evidence.py) against its editorial address. Require that
no selected row ties a duplicate alphabetic projection. Record true
correspondences gained and lost from the previous pass. For mistakes, count how
many of the two addresses also occur on the opposite side. Check common book,
common chapter, adjacency, a shared eight-word run after removing nonalphabetic
tokens and whether the exact proposed **pair** of complete wordings occurs at
any one training address before masking.

Give the [writer](../write/program.cpp) only paired full tokens, sorted on
source then target. Use the same discoveries in reverse order of the editions
for the opposite writing direction. Every run learns exchanges afresh. Both the
divisions within a pair and the decisions to write another exchange use the
[original procedures](../../write/procedure.md). Thus, changing the discovery
round changes which training passages meet, while changing Strong to Seed alters
which intervals inside those passages can supply evidence. The prompt always
gives a complete source and the true target opening. No requested answer or
other prompt updates any learned table.

## Other comparisons

- Check all five overlaps. Compare `second` to the first and third rounds, to
  copying after literal placement, to copying at Strong's chosen source
  position, to using unpaired neighbor frames or target evidence alone, to Seed
  and to stopping after the first change. Also compare `second` to `shuffle`,
  which orders the discovered pairs by a digest of both wordings and moves the
  targets one step around that circle. The same two inventories remain available
  to the writer.
- Compare `thin` at each overlap to `thin` at zero. Retain the same number of
  second-round pairs everywhere, taking the first pairs in the digest order.
  Also compare with `thin_first`, downsampling the first round in the same way.
  Use the smallest count across both rounds in all 14 trials for the given pair
  of editions. This controls the number of examples supplied to the writer. The
  mix of examples and the number of tokens can still change.
- **With editorial keys**, when there is overlap, compare the same second round
  with three controls. Give `oracle` every available true pair. Give `verified`
  only the correct discoveries. For `shuffle_errors`, keep those correct pairs
  and rotate only the erroneous discoveries by the same digest rule. Keep a lone
  error unchanged. Count any correct associations created by chance. The latter
  comparison fixes both inventories. The comparison to `verified` changes their
  sizes.
- **With editorial keys**, at zero overlap apply a stronger screen to the
  second-round discoveries. Keep `remote` only across different books when all
  four original wordings at these two addresses have at least four alphabetic
  tokens, and no run of four such tokens in either wording of one appears in
  either wording of the other. Remove nonalphabetic tokens before checking. This
  uses even the two unavailable versions and follows discovery, so earlier
  proposals can still have influenced these choices. Compare with rotating those
  same targets, copying, unpaired evidence, Seed and stopping after the first
  change.

Use the [shared scoring panels](../write/reference.py). In particular check
whole passages from Start, the sixes and complete endings after six supplied
positions, new next words, and Hard. Hard requires at least two distinct new
lexical spellings in the next six, absent from the source and prefix, a six
absent from training and both visible inputs, and a passage clear of the
[earlier overlap screen](../prompts.py). The screening uses the full shared
corpus even when we withhold part of it in a trial. Recount the primary paired
results directly from the [text ledgers](verify.py).

## Can two wrong matches supply a useful change?

[Trace](trace.py) the `remote` diagnostic in the disjoint-book trials. Use clear
passages with a nonempty opening followed by a lexical token. Require that
`remote` actually proposes a next lexical token absent from both parts of the
visible request, and that exactly one of this answer and the one with the same
targets shuffled gets the next token right. A loss can replace something the
writer could have copied.

Reproduce the answer using the
[separate enumeration of positions](../votes.cpp). Require exactly two votes
from two different training pairs for the exchange that supplies this word.
Order by SHA-256 of the source, tab and visible prefix. Keep one question per
distinct exchange, up to six each for gains and losses in each half and
direction.

Omit each supporting pair separately from the writer's training evidence. Repeat
with two other pairs, in witness order, choosing the smallest sum of the two
absolute differences in token counts, breaking ties in training file order and
excluding the witnesses and any control already used. Leave the original
discovery and screening fixed. Rebuild the writer after each omission and check
the next word. This tests selected decisions with unusually few votes. It gives
no overall rate of learning from noncorresponding passages.

## Development observations

In pilot training the two complementary trials together give 6,311 second-round
proposals even at zero overlap. The complete wordings in 106 of these pairs are
attested together somewhere in the original training corpus. At a quarter
overlap the procedure found 4,211 of 5,718 common addresses among 8,484
proposals. These observations motivated the separate controls for erroneous
pairings and for other wording of the same material. We also tested the writing
and omission code on 5,510 openings from the first 180 pilot development
passages in one disjoint-book trial before adding the matched first-round
sample.
