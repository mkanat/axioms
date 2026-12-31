# What does more text buy the replacement writer?

This is an exploratory check using only the already-open development questions
and training observations. In the small rehearsal, choosing a replacement with
all four positions tied the same rule using only pages. After full training the
position rule gained 1,013 exact replacements on the development questions. The
rehearsal and full development study asked different questions. Hold them fixed
here.

Use all 25,324 development questions with only the original expression and four
exterior positions visible. Run the [original writer](../write.cpp) with its
direct alternatives. Reuse the original IDs to address spellings. Remove all
indirect and ordinary observations. First verify that every retained full-data
output equals the original full-data output.

Assign training articles to 300 buckets by the first eight bytes, unsigned
big-endian, of SHA-256 on ASCII `growth/{decimal page ID}` modulo 300. Make
three disjoint blocks of 100 buckets each. Within each block take the first 3,
first 30 and all 100 buckets. These nested samples use about 1%, 10% and a third
of the original contributing articles. Count the actual pages, uses and distinct
alternatives in each.

For each sample distinguish two kinds of additional evidence.

1. Take every occurrence of the **same unordered exchanges** in the full
   training inventory. Do not admit any new alternative even if it was seen for
   that term on an extra page. Verify exact equality of the available pairs
   before asking the same questions with the larger evidence.
2. Admit **all** remaining pairs and their occurrences. This is the original
   full study.

Count exact matches against the unseen replacement at construction time,
including unanswered questions as misses. Compare the page-only common choice to
the four-position ranked choice with earliest-available witnesses breaking ties.
Keep the corresponding two-neighbor, reflected, unpositioned and separate-column
checks. Compare on the same original sites as the evidence grows. Record the
number of sites with a choice, with at least two options and with the correct
answer in the inventory. Check gains, losses and the concentration of changes by
source and article. Repeat on questions involving a Collection, strict
spellings, and immediate neighbor pairs unseen throughout full training. A
sample can have its own first witness and tie order.

Keep replicates separate. Samples from different blocks share no articles at the
same fraction but use the same questions. Their expanded evidence can overlap.
No effect in this check can confirm a result on the held-out test split or
establish the amount of text required for unrelated tasks.

## Additional check after the first development comparison

More witnesses change both positions and frequency. To separate them, leave
every training exchange, every frequency and the earliest witness of every
alternative in place. Reveal the four exterior positions only on the pages of
each sample. Where a position is unavailable, use zero, which can never match a
visible word. The page-count control must always match its original full answer.
Require the position rules to reduce to this control when all positions are
hidden. Require the rules to reproduce all six original outputs when every
position is visible.

Report gains and losses against the constant page-count choice, and gains and
losses against the previous nested sample within each of the three blocks.
Repeat on fixed spelling, Collection, previously unseen neighbor, competing
alternative and reachable groups. Use strictly the same development prompts as
above. This second check was designed after the sample and expansion results.

## Inspect disagreements

The additional check found losses when very few positions were visible. On the
same development runs, inspect each disagreement with the page-count rule.
Reconstruct the number of simultaneous matches in the best individual witness of
each competitor and how many articles reached it. Separate 1 to 4 matches, one
or multiple supporting articles, whether the page-count choice had any visible
occurrences and whether it achieved the same number of simultaneous matches.
Require every changed choice to have a positive match and a strict advantage on
the first or second comparison. Keep paired counts by article and source term.
This inspection only explains the development curves. It does not select a new
rule.
