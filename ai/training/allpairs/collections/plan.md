# Before scoring

Use the prepared Brown train split only for discovery, retaining punctuation and
casefolding. Use dev to check the implementation. Score test once after freezing
the rules. Other experiments have used these same document splits.

Start with every token and allow every contiguous binary union observed twice
(overlap allowed), repeating to saturation. Preserve row/start/stop and all
successful splits. Compare requiring two different immediate neighbors on each
side (including sentence boundaries) for a compound origin, either only at its
root or at every compound node in some derivation.

Assign two supplied fills of different widths to two hidden slots. For each
held-out sentence and each width 1 to 5 select one uniformly random occurrence
of that width with fill and both touching neighbors alphabetic, if possible. Use
seed 31 and file then width order. For each pair of widths independently,
shuffle both lists and pair greedily to distinct sentences without reuse within
that comparison. Repeat separately matching both first and last fill tokens,
using all eligible occurrences instead of the random sample for this hard
control. In each slot expose the entire remaining sentence. Count original
assignments, swaps, ties (half credit), decisive changes and paired credit gains
and losses. These are correlated comparisons, not independent samples.
Reconstruction does not judge whether the swap also makes sense.

At each of four joins, consider every contiguous training span crossing the
join, bounded by that fill on the inside and by its sentence on the outside.
Each matching pair of touching pieces yields (total length, joint count). Pool
these tuples for the assignment, sort descending and compare lists
lexicographically. Test just single words as pieces, all spans including
singletons, recurrent pieces (words always allowed), root diversity, recursive
diversity. Include a negative control reversing each training sentence for word
joins. To isolate evidence from selection compare recursive diversity with an
equal number of uniformly sampled recurrent-piece matches per pair of
assignments pooled together (seed 47). Break no residual ties. Report also when
no original full fill with either immediate outer neighbor has a training
witness (both fills), and when recursive filtering differs from root-only
filtering in the evidence available. Count coverage of long pieces and matches
on both sides of a join. Do not tune on test.
