# Can joint positions decide after every shorter count ties?

This is a follow-up to the [development results](../results/dev.tsv), which were
already known. In those results the largest counts at ten signed joint positions
beat the same vote without fixed spacing, yet the direct Short and Strong
controls did better on the original ties. This plan fixes the new selection and
comparisons before counting how many ties remain or scoring them. It uses the
[same observations](../plan.md), with no further training scan.

In the paper's
[position tables](../../../../../symbols.md#2-similarity-by-set-of-positions) an
exact count in a particular column can resolve a choice. A further question is
whether
[combining observations](../../../../../symbols.md#4-combining-the-matrices)
from two earlier origins can help when the exact following columns are equally
supported, even after shortening the observed ending.

## Which answers are still available?

Keep the original sample of whole articles and the original order of the
[eligible alternatives](../plan.md#original-candidates), including End. The
longest observed ending has width W. Every proposed answer already has the same
highest count after that ending.

| W | Further conditions                                                                                                                  |
| - | ----------------------------------------------------------------------------------------------------------------------------------- |
| 1 | Retain every alternative.                                                                                                           |
| 2 | Retain all attaining the greatest count after the last visible Mass.                                                                |
| 3 | Retain all attaining the greatest count after the last two Masses, then the greatest count after the last one among those retained. |
| 4 | Exclude. The three-Mass ending followed by the answer needs a four-Mass observation absent from these tables.                       |

Verify on every W through three that the earliest survivor gives the same word
as [Short Column](../../../literal/controls.md), using the saved exchanges.
Write a new decision only where at least two answers survive. At W one there is
no observed final two-Mass ending. At W two its count followed by each contender
is the tied first count. At W three we retain its maxima. Hence both the
last-Mass count and the last-two count must be equal for all survivors of every
decision. Assert this while writing.

## What can break the remaining tie?

For each of the ten signed pairs among the last five visible positions, count a
vote for each survivor reaching the largest positive number of training
witnesses with that answer. Recompute the largest values among **survivors**.
Return the word with most votes, resolving any last tie in original order. This
is the primary choice. The principal references are always Short and the
[selected Strong exchange](../../../literal/selected.hpp), which may answer
outside the survivors. Strong is available only on full development.

Repeat the [position controls](../plan.md#positions-compared) on exactly that
surviving set. Include votes on individual positions, moved and unrestricted
spacing, joint observations touching the final visible Mass and those with no
adjacency. Also compare occupied positions, summed counts, whole training
frequency, and the saved joint answer before these restrictions. Check the
latest survivor and the latest among tied joint winners as order controls. No
new decision elsewhere is allowed.

## Evaluation

Select and save decisions before reading outcomes. Compare each reference
against the primary choice on the same requests. Report exact next-Mass counts,
including End, changes, gains and losses, pages with net gains or losses and
largest page movements. Record how often the author's answer is among the
survivors. Reconstruct the all-opening totals separately for replacing only
Short or only Strong at these requests, keeping the original scores elsewhere.
Reuse the pre-existing baseline totals for this accounting.

Give all original tie and alternative counts by W, exclusions, single survivors
and remaining opportunities. Separate W, clear paragraphs, entirely alphabetic
visible words and survivors, presence of End, two versus at least three
survivors, actual removal of options, all five pair witnesses for every
survivor, and the first remaining request per article. Separate unique joint
winners from ties, and proposals strictly inside the survivor order. Separate
Strong matching Short, selecting another survivor or answering outside the set.
These last three groups need no author outcomes for their definition.

As a check on order, split two-survivor cases by which receives more joint
votes, keeping equal totals separate. Repeat the split for first and last among
at least three survivors, using votes against **all** survivors. Compare both
endpoints and the primary choice. In particular, when there are only two
survivors, check whether favoring the later one is justified when its vote count
exceeds the earlier one's. These overlapping subsets are descriptive.
Development results here cannot establish accuracy on an untouched partition.
