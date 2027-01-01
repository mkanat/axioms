# Is the warning useful when we hold the words fixed?

In the first [fresh comparison](local-plan.md), just 22 of 923 paired books kept
the same source word. Matching by word instead left 200 comparisons and only 31
differences in acceptance. Those results suggest that a stricter check is
worthwhile. Freeze this check before looking at its inventories or judgments.

Take the next unused 3,000 books at indices 13,000 through 15,999 in the same
ordering. Use the 606 pairs, capitalization, terminal punctuation, length and
internal-word requirements as in the [original plan](plan.md). Exclude copies of
eligible training rows and repeated paragraphs anywhere in this slice. Require
exactly one missing signed side of the replacement B. For each trial match **the
same book, A, B, missing side and other neighboring token**. On one use the
missing side must have been seen with A. On the other it must also be new for A.
Require different paragraphs. Prefer the earliest use by digest on each side,
then select one eligible match per book by digest of book, A, side and shared
neighbor. If some books have no match, leave them out and show the count. Report
how many different transfers, positions and book IDs remain, including any
dominant direction.

Review both full constructions from every selected match. Keep paired outputs in
separate packets and mix in 120 unchanged originals. Use the same independent
readers and [rubric](../single/rubric.md) with lead review of every
disagreement. The warning helps if it selects more grammatical changes than it
loses and fewer failures. Count paired changes instead of treating the two
groups as independent samples. Show sensitivity to omitted high-frequency
directions, uncertainties and ties.

We will grade the entire finite inventory, so even small differences can be
counted. As a scale check, conditional on independent discordances with equal
chances under a hypothetical null, use an exact one-sided sign test at 2.5% and
report power if the gains outnumber the losses two to one. Treat a design with
less than 90% power there as weak for that contrast. The main reported result is
the finite count. Repeated words, editions, authors, differing paragraphs and
shared readers prevent a claim of independent English trials or a causal
interpretation.
