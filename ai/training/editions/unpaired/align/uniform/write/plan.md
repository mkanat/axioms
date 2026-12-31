# Does recovering more passages help the writer?

This is an **exploratory supplement**. We added it after freezing the
[main study](../../../plan.md), on seeing the BBE and YLT
[pilot retrieval counts](../../results/bbe-ylt.uniform.tsv). This supplement's
comparisons were chosen from those retrieval counts before inspecting any
writing scores for this experiment or opening the new editions. The main
program, conditions and endpoints stay fixed.

In the pilot, removing individual word exposure counts from discovery recovered
17,779 corresponding passages with 236 wrong pairings. The main second search
recovered 16,889 with 330 wrong pairings. The extra 890 correct matches could
give the writer more evidence. Changing which words and positions have several
witnesses could also change what the writer gets wrong. The 94 fewer mistaken
pairs need not be the ones that affect writing.

## Comparisons

Use the [same writer and controls](../../../write/plan.md) in separate processes
and the **identical requests** as the main study. For the pilot use BBE and YLT
with the original development books. For the new collections use one and two
with their test books. In each case write in both directions. For the reverse
direction exchange the selected passage pairs intact and sort the writing
examples again by their new source then target. The writer learns its own
smaller units from those texts. This test changes what pairs it receives. Its
own treatment of repeated words remains fixed.

The focus is Strong with the [uniform second search](../plan.md), called
**second** here. Compare it with the main second search and with the uniform
first search. Use exact agreement on the next six real tokens from every
nonempty opening with at least six positions left. Pool those openings in the
two new directions. Also report each direction separately. Do the same on the
pilot as a separate comparison. This comparison was motivated by that pilot.

- Include all eight selections of the uniform study. Compare second with first,
  third, topic, opposite, rotate, normalized and screened. For the last of these
  also compare with the original **flat** selection. Both use the original
  learned links with unit votes. The final search in flat requires uncommon
  words. Compare first with the original **order** for the same difference
  without any learned links.
- Hold the number of selections fixed at the smallest of main second, uniform
  first and uniform second. From each take that many whole pairs ordered by the
  [same digest](../../../controls.py) of their full token sequences, including
  punctuation. Restore the usual writing order. Use identical selected pairs in
  reverse. These three controls test the particular sample at a common size.
  Require the sample that kept every pair to reproduce its original forecast
  file byte for byte, including when that sample is the main second selection.
- Shuffle the targets in uniform second by the same digest and cyclic
  displacement as in the main study. Require **Loose** and **Pivot** to produce
  identical answers when given this preserved inventory without pairings.
  Compare Strong on the two assignments. Compare Strong with all six other
  writers on uniform second.
- Reuse the sealed main first, second, order and oracle forecasts after
  verifying their training files, requests and ledgers. Keep the main oracle as
  the explicit editorial comparison. No editorial training pairs enter the
  supplemental generation step.

Record all new forecasts in both directions for a pair and their digests before
opening the evaluation records for that pair. Require the original request
coverage and ordering, and check every outcome in its own book. Report gains and
losses on the same openings, the number of directions improving and declining,
and the number of books improving and declining after adding changes in both
directions. Include every primary writer's totals on the
[common panels](../../../write/interface.md) and paired counts for six, hard,
new, start full, complete after six positions and the two-new-spelling subsets
of those complete answers. The openings overlap. Treat all results as
descriptive.
