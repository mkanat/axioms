# Can we align two positions after removing every shared word?

[Alignment by Mobility](../../../symbols.md#alignment-by-mobility) and
[alignment by Meaning](../../../symbols.md#alignment-by-meaning) suggest
investigating correspondences even between rows with no identical words. In the
[first study](positions.md) the easiest signal was whether neighboring spellings
were shared. Among 15,253 training articles in B, comparing the six preceding
positions in arbitrary order yielded 13,053 correct reciprocal assignments and
seven wrong ones, compared with 3,286 and ten from learned signed
correspondences. This development follow-up asks what is left if we withhold
even those shared neighboring words. This plan follows the above training
results and single-value development comparisons. The new measurements have not
yet been made.

## Hold four origins fixed

Use the two verified four-digit origins per article in the first study,
including those located after position 36. Test on all eligible equal-title
pages independently in `calibrate`, `dev`, `test` and `reserve`. Use `train`
only to observe the correspondences. All four openings are defined by
**positions**. Use exactly the positions visible to the first study, the
preceding six Simple tokens for each of two origins and both sides up to six
positions in ordinary English.

Keep only alphabetic Masses and drop every spelling shared across the two
editions in those four windows. Preserve the gaps. Now no visible word in the
Simple windows was seen in the ordinary windows of the question. The operation
itself uses the intersection and the gaps can carry information. Compare
instances where no removal was necessary. These are deliberately restricted
questions. No claim about the two _complete_ passages having disjoint
vocabularies is justified.

## What supplies a new correspondence?

1. Compare correctly paired and deliberately swapped training observations
   around the same two origins in A. A signed observation relates one Simple
   word at a fixed offset to one ordinary word at its fixed offset. For the main
   test require support from at least two articles and strictly more articles
   under the intended assignment than the swapped one. To test a reversed rule
   exchange the two counts. Also compare using two observations alone, ignoring
   their positions, reversing the ordinary offsets, treating every spelling as
   the same symbol, and requiring different first and last two letters.
2. Now hide the numerical identity of both B pairs and withhold B's actual
   assignments. Align them using the strict reciprocal comparison of the
   preceding six positions in any order from the first study, with spellings
   available. Keep only the 13,060 resolved pairs. Use their **inferred**
   assignments in the same tally as A. The main trial uses this enlarged table.
   Compare to A alone, reversing each of the new assignments, aligning them by
   order, and assigning them by their actual values. This is the proposed path
   from known Masses to new alignment to new pairs of Masses to a new placement.
   Reversing or revealing the added assignments preserves the set of individual
   observations on each side.
3. Check a second source of proposed assignments for B using only words left
   after masking B the same way as the questions. Use A's main test from step
   one for this check. Prefer treating an unresolved pair as unresolved to using
   reference order. Test this as a separate, more demanding second pass if there
   are any strict reciprocal matches in B.

For each of four possible position matches count supported positions from each
side as in the first study. Prefer the assignment with the greater **sum** of
those counts over its two matches. Report the requirement of strict reciprocal
agreement as well. With an empty row on any side, abstain for the strict task.
The summed comparison can still use a clue at the other position. No evidence
anywhere is a tie.

## Checks on interpretation

Most paired descriptions present both dates in the same order. The main measure
gives the original and reversed-order groups equal weight, each tie earning half
credit. Always report each group's raw wins, ties and losses as well as the
natural proportions. The simplest ordinal and completely unresolved rules both
earn half credit on this measure. Also report the cases where all four windows
retain some words. Check what changes when admitting the reciprocal B rows, when
keeping only repeated spellings from A, and when using just the covered
positions with no lexical distinctions.

The correspondence between a pair of words can reflect related use or opposing
roles. A correct alignment can come from ordinary shared topics or a distinctive
register. Examine examples in both directions and keep the independent judgments
separate. The blind readers do not supply any of these decisions.
