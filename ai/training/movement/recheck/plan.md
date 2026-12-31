# Does the evidence add to the spelling?

Fix this comparison before reading or scoring the new edits. The first reading
of the [earlier panel](../README.md) and its independent rereading both favor
moving words ending in `ly` over moving other words around the same pivot. They
do not tell us whether the other conditions on positions help.

Keep the discovery material and resulting movements. Use the first 1,250 PG-19
training books and the development text only to check that enough comparisons
exist. Use the next 12,750 books for the new sample. We checked supply during
the scan. Reserve the last 14,600 for a separate recurrence check. Other studies
used these books. Different editions and passages can repeat.

## What can be compared?

Keep one-word movers A ending in the discovered two letters and with **zero**
witnessed movement in discovery. Look at `X A B Y` and `X B A Y`, all alphabetic
after case folding, with A and B different. Require the reverse adjacent pair
absent throughout discovery, neither new edge an immediate repetition, and a
pivot B around which at least two words of this ending moved. Require `X B` and
`B Y` each observed in discovery, possibly in different places. Cut at paragraph
start or immediately following a terminal mark, through the next period,
question mark or exclamation mark. Use 6–36 tokens including that last mark.

Compare two pieces of evidence from discovery.

1. The **shorter form** `X B Y` occurred exactly once, or never.
2. **Other movers** are at least two distinct words with this ending that moved
   around B sharing X or Y at the corresponding end, or none.

Exclude higher counts for the first comparison and the middle count of one for
the second. Other movers need the entire set of three local arrangements in the
[initial experiment](../README.md). A cannot itself contribute. The two pieces
can occur separately or together.

## Two tests with the spelling fixed

1. **Same sentence.** Look for a single occurrence of A with both possible moves
   eligible. Require exactly one side to have both kinds of evidence. In hash
   order of source occurrence take up to 210, one per book and mover. Compare
   both readings of the supported move to both readings of moving in the other
   direction. Split by which evidence is missing. Also compare with always
   moving left or right, uniform choice, choosing the more common pivot by
   number of other movers anywhere, and choosing by the larger product of the
   occurrence counts of `X B` and `B Y`. Split ties equally.
2. **Same two words and direction.** Find four different sentences with the same
   A, B and original order, one in each condition. Exclude movers and books used
   above. Take up to 210 such sets in hash order of A, B and direction. Use no
   book or mover again. Prefer closer occurrence counts for `X B` and `B Y`
   (minimize summed differences in powers-of-two bands), then closer sentence
   lengths. Compare paired gains and losses when adding one kind of evidence
   while keeping the other fixed. Report how closely the counts match and check
   the results on closer pairs.

Use two [readings](read.md) by new agents per edit. Keep different edits for the
same A out of each reader's packet. Use independent orders and sequential IDs.
Count an edit successful only when both give `r`. Retain all cases, including
uncertain and disputed ones.

Search separately for the proposed order between X and Y in the final books.
Also report recurrence of the two inside words only. In the second test this
last result must be identical across all four conditions. The question is
whether the exchange could have been written there, with no claim that this
settles the sense. Report reuse of the original wording as well.

This is a deliberately narrow control. Both tests only compare words for which
these contrasts can be formed. Spelling, frequent pivots and discovery of each
edge separately are shared. Only the first test holds the actual sentence fixed.
Different outside words can change the sense and style. None of these tests
estimate a success rate on arbitrary English sentences.
