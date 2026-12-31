# Transfer one confirmation rule to the broader sample

This supplementary plan follows a development result in the main study. The
longer training suffix alone did poorly on the enriched development openings.
The same switch with confirmation looked more promising. Here we test the rule
on the [fixed tenth-position sample](../breadth/PLAN.md). That sample includes
some cuts from the main study and the same articles. The two measurements are
dependent. The fixed-cut coverage counts were known when writing this plan. We
have not read direct outcomes on that sample. Do not alter the original
comparisons.

Use the prior paragraph agreement answer when its trigger is active. Compare
three choices on exactly the same requests.

1. Always prefer the prior paragraph agreement when active.
2. Switch to the direct whole continuation when its extended literal suffix is
   strictly longer. Ties stay with the earlier paragraphs.
3. Make that switch only with all three confirmations. Require agreement of the
   extended greedy and whole methods through six or End. Require the whole
   proposed path after the extended suffix on at least two distinct training
   pages. Require the prior paragraph proposal on no page at that same suffix.

All three leave the direct answer unchanged outside the trigger. Compare with
the extended whole direct fallback. Count paired gains and losses over all fixed
cuts and all screened fixed cuts. Report net changes per 10,000 such cuts,
distinct better and worse pages and effects after dropping the ten largest pages
or one page with the strongest gain. The principal trigger is at least five
ordered agreements covering half the longer opening. Also show all last-three
matches and the original recurrence trigger. The main outcome is through six or
End. Check the next token and six actual text tokens separately. Report the
tradeoff in the [sequence-novel subset](../breadth/PLAN.md).

## Independent position check

The [forward reader](forward.cpp) handles literal paths with at least three
visible symbols, optionally ending at a boundary. It scans training tokens in
order, selecting a three-position anchor containing a rare Mass for each
request. The integer lookup narrows the candidate list only. It compares every
symbol before counting any witness and never combines paragraphs. Keep the
earliest qualifying position on each of the first two distinct pages.

Check this against the primary reader on the complete literal support questions
in the main study, requiring byte-identical records. All words of every proposed
path include a fixed internal triple. When the main reader uses such a triple,
all satisfying positions have the same two immediate predecessors at the
indexing position. Position order within that group follows the original text.
This makes even the particular witnesses comparable. No answer is needed to
perform the check.

In the fixed-cut supplement the largest pages are those with the most
denominator cuts, ties by first appearance. Inactive pages contribute zero
change. For the separate novelty diagnostic restrict the denominator to matched
openings with absent sequences, because the fixed-cut scan checks lexical
novelty only when a match exists. Also report its net effect per 10,000 of all
screened cuts. Every direct whole answer comes from training, so replacing a
successful local suggestion on an unseen sequence can only hurt this measure.
