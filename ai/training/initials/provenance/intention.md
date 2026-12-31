# Should we keep the literal answer for a familiar opening?

This is a separate follow-up prompted by the development proposal counts in
[the provenance check](plan.md). Test predictions and the original study's
aggregate results are already available. At the time of writing, we have yet to
inspect the test results broken down by the proposed long form. The test
counting jobs have started. This is a check on a second split of a known study.

For each activated projection let L be the visible interval from the first
position chosen by the writer through the last word before the parenthesis. Let
w be the short form it proposes. When a training paragraph contained `L (` but
**none** contained `L ( w )`, both after folding case, restore Literal.
Otherwise retain the original choice. Use no reference information. Compute the
same condition for either length, keeping the two-position spelling criterion
even when scoring one token.

Compare Prefer with this change against Prefer on the exact next **two**
positions across all openings. Also compare Revised against the same change to
Revised and repeat for one position. Count right answers, gains and losses, and
how many pages favor each choice.

Check two looser conditions on the same prompts. One restores Literal whenever
`L ( w )` has no witness. The other restores Literal whenever `L (` occurred.
Show the direct effect of both and the gain in each component of the proposed
test.

In development the proposed exception would replace 78 exact pairs with 135 for
Prefer among 1,787 occasions, and 95 with 299 for Revised among 4,998. The
[saved proposal analysis](issued.py) already measures the relevant counters in
the `missing_whole` group. The controls are the `new` group, and `missing_whole`
together with `witnessed`.
