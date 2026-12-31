# Does a repeated expression account for many successes?

This diagnostic followed a concentration check on development pages. Thirteen of
the 63 Signed paragraph gains in that check involved just one change, `Draft` to
`draft`. No answers change in this analysis.

Use one question per article in each of the two
[single-introduction comparisons](plan.md).

1. **Paragraph.** Rewrite just the first row changed by Signed, using all its
   edits. Score the difference with copying under the article's usual cap on
   repeated references. Use the leftmost accepted change in that row to check
   recurrence.
2. **Two uses.** Take the first completed pair of uses as usual, using the
   signed difference in support for Y and X.

Group each by exact exchange X → Y. Group it separately by the positions two
steps on either side of the **first X → Y in the introduction**, keeping the old
flanks and dropping X. Stop after including a boundary. The frame can thus be
the same for two different exchanges. Comparisons are case sensitive.

In `templates.tsv`, `one_exchange` and `one_frame` keep the first example in
each group, visiting pages in ascending order of SHA-256 of `reuse/templates/`
followed by the decimal page ID. `one_each` admits a page only if neither group
is represented among those admitted already. The `unique_` rows drop a group
entirely if it occurs more than once in the comparison. `unique_both` keeps only
examples passing both screens.

The [check](templates.py) verifies that the original scores agree before
removing any pages. It can detect the influence of exact repetitions within each
task and split. Shorter repeated material, larger templates with varying flanks
and related editorial projects can survive these checks. See also the separate
removal of complete repeated references in the [original plan](plan.md).
