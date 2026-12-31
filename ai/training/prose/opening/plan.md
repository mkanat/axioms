# Does the opening of any paragraph support a later return?

We are transporting the
[single-site comparison](../../recurrence/single/README.md) on the 2023
introductions to [2026 prose](../../corpus/links/README.md). That result
suggested that a literal writer should sometimes use an observation matching two
separated parts of a passage, and sometimes write a phrase seen only in the
opening. How much of this depends on the special role of an article
introduction?

This plan precedes scoring either split for this comparison. We have seen
results on related text, earlier work on the 2023 pages, source and shared
ledger summaries, and the number of returns in training. We do not choose a
threshold on development. The new split contains many subjects and texts also
present in the earlier snapshot, and articles within the new corpus may concern
related subjects. This is a transport check within English Wikipedia.

## The comparison to transport

Use [the common requests](../files.md), one independent opening for every
nonempty prefix of each paragraph, including the cut before End. The writer has
just the case-folded Masses up to the current position, the fact of the
paragraph start, and training observations. The hidden answer may contain an
earlier End or six ordinary positions. Training treats each complete paragraph
as a unit. An article can have many paragraphs and may support many votes. It
counts as only one article when we require independent pages.

Take the original [two-origin rule](../../recurrence/plan.md),
[Exact first comparison](../../recurrence/structure/comparison.md) and
[switch](../../recurrence/single/plan.md) unchanged except that they operate on
these paragraphs, with article identity for counting distinct training pages.
The free parameters below came from that earlier work. The basis in
[Similarity from Symbols](../../../symbols.md) is alignment by Mass and
Collections, signed positions, varying interiors, and the difference between a
single observed position and evidence for Mobility.

1. Consider each possible initial Collection X, one through five positions, with
   all-letter Masses at both edges and at least one all-letter Mass observed
   **fewer than 100,000** times in training. An unseen spelling has frequency
   zero. Write the visible opening as `X B G C`. Initially B has two positions
   immediately after X and C has the last three positions. G may be empty. Keep
   all four intervals disjoint.
2. A witness has the same B and C. Its own X (call it Y) and G can have other
   lengths and spellings. For each training paragraph, cut and qualifying width
   of Y, check whether the entire Y recurs beginning at one of the next six
   positions. Keep the earliest such return, even if its end is beyond the sixth
   position. Also keep the nonreturning witnesses. Only the training side can
   use positions beyond a cut to identify such returns.
3. Both the initial B and C and any extensions require returning witnesses from
   at least three distinct articles, and at least three distinct spellings of Y.
   These are separate conditions. Extend B to the right and C to the left up to
   12 positions each, without overlap on either side. Choose the most matching B
   and C positions together, then longer C, then more returning witnesses and
   finally shorter X.
4. Of the training observations with the chosen B and C, prefer those matching
   **all** of `B G C` identically. If none do, keep those with the most matching
   positions extending the two ends of `B G C` without overlap, including the
   original B and C. That number is L. These final observations can comprise
   just a single site.
5. One vote per retained site. Replace the first complete return with the
   corresponding positions of the recipient X, shifting the later words by the
   change in width. Vote for this entire sequence, truncated at six positions or
   an earlier End. Count the positions within X as distinct markers before
   spelling them out. Nonreturning sites give literal votes. Resolve ties by the
   earliest contributing site in paragraph, cut, width order.
6. The [One](../literal/plan.md) comparison keeps the longest continuous ending
   of the visible paragraph seen in training at least once. Call its length W.
   Take the most frequent whole reply at that width. When **L > W or the winning
   proposal uses a position of X**, override One with that proposal. Otherwise,
   including when there was no qualifying frame, keep One. An abstention counts
   as a miss.

## Primary and secondary observations

The primary endpoint is the change in exact six-token recoveries compared with
One over **all cuts with six ordinary tokens available**, punctuation included.
Also show gains and losses on paired cuts, the number of articles with positive
or negative net changes, changes on the first switch per article selected before
requiring six remaining, and results for first versus later paragraphs. The
first paragraph is the first retained prose paragraph. Report agreement on the
next position including End, on two or three real positions when available, and
through earlier End or six. Report the exposure checks for completely shared
paragraphs and 32-position runs, novel sixes and the subset where the visible
prefix so far has no shared 32-position run. These checks concern evaluation
only.

Compare three writers on identical selected observations and identical switch
decisions. Count literal proposals, insert X in the earliest site of the winning
literal proposal only after choosing, or combine by positions of X before
choosing. Shift X one position later within the visible prompt, with the same
number of tokens, to check the placement of the source. Repeat the literal, late
and moving comparison on **every** eligible opening to avoid selecting only on
the moving vote. Also consider switching for returns alone or greater length
alone, moving on the earlier pool before Exact first when the vote for a return
has at least two witnesses, and choosing by columns for a separate one-position
comparison. Keep One by column as the corresponding literal comparison for the
last.

For scale sensitivity, repeat the main rule using **1,000,000** for the training
frequency limit, roughly accounting for the tenfold increase in training
positions. The scaled rule remains secondary whatever its outcome. Use the 2023
development observations to verify implementation fidelity at the original
cutoff, and small independently enumerated fixtures for multiple paragraphs per
article and other boundary cases. Do not evaluate the 2026 test split until the
code and the joint protocol are fixed.
