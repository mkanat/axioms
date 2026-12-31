# Are most gains repetitions of a few phrases?

This is an audit of the [original transfer](../plan.md), specified after seeing
the development results by article, paragraph position and exposure. A cluster
of successes on similar introductions could extend across many articles. The
first switch per article would still permit that dependence. We do not alter a
forecast. We measure the concentration of correct six-position changes before
extrapolating from them.

## Which observations can repeat?

Use the 100,000 cutoff and every original switch, including unchanged answers
and cuts too close to the end for the main endpoint. Group by each of four
identifiers separately.

1. The first **two positions of B**, immediately to the right of X. This usually
   stays fixed when C shifts at successive cuts. It groups distinct frames and
   can combine unrelated constructions beginning with the same two ordinary
   words.
2. The full **minimum frame**, those two positions and the last three of C. A
   shared extended frame implies this match. A changing C can give many frames
   from one paragraph.
3. The **earliest supporting training article** for the winning moving vote. A
   tie in vote counts has already been broken. Other supporters may come from
   different articles. This measures repeated use of a designated source and
   cannot assign the whole vote to it.
4. The **recipient article**. Reproduce the published first-switch comparison
   and net article counts as checks.

For each grouping, preserve prefix order, choose the first switch per group,
then require six real positions. Also check the first per group **and**
recipient article. For all switches count gains, losses, groups with positive or
negative net changes, the number with gains on sequences absent from training
and the number of groups accounting for at least half the gains or novel
recoveries. These measures count exact case-folded text and punctuation. They
cannot tell if two differing phrases are variations of one construction.

## What remains after the busiest groups?

Remove the top 1, 10, 100 or 1,000 groups by number of switches, including
switches occurring before an early End. Independently remove those with greatest
net gains and those with most successes on the author's unseen sequences. Use
descending counts and then ascending group ID to break ties. Two-token group IDs
sort the pair of integer spellings in reading order. Show results after each
removal, dropping no more than the total number of groups. Ranking by favorable
answers is explicitly in hindsight. None of these comparisons supplies a new
switching rule.

Report the original switch, switches in first and later retained paragraphs,
switches issuing a return or with no return marker, and switches on paragraphs
without a complete training match or a shared run of 32 positions. The first
switch in each subset is selected within that subset. The main check is whether
the **first switch per minimum frame** and the **remainder after removing the
100 busiest minimum frames** both retain a gain. Compare the broader two-token
grouping as a check on how much an answer depends on what we consider a shared
pattern. These are measurements for this source, without a claim of independent
sampling.
