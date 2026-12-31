# Does a repeated match matter?

This follows the
[development inspection](../size/README.md#inspect-the-conflicting-choices). It
was specified after the original protocols, the dictionary results and
development comparisons, before opening the revision test data. Keep the whole
[original writing study](../plan.md#writing-an-altered-expression) unchanged.
The replication uses only its original full-training conditions. The nested
draws remain development-only.

## Reconstruct disagreements

Freeze the original answers first. Before looking up targets, use the original
five-integer questions, answers, and training observations to reconstruct the
evidence where **ranked** and **common** differ. Both chose among all direct
partners of X with equal coverage. For each of their two choices count the
following quantities.

- The largest number of exterior words matching simultaneously at the same
  signed positions on an earlier exchange involving that choice and X, in either
  order.
- The number of **distinct articles** attaining that count.
- The number of distinct articles supporting the pair at all.
- Whether the best matches include at least two different full exteriors.

Check that ranked has a strictly larger first count, or the same first count and
strictly larger second count. Check that common has at least as many total
articles. Use each page only once per count. Two articles can attain the same
number of matches at different positions.

## Compare the actual replacements

The primary table has four rows for the winning number of matching positions and
two columns for one versus multiple articles attaining it. In each cell count
where ranked alone recovered the entire new expression, where common alone did,
and where neither did. Compare every such disagreement. The primary pattern of
interest is whether the combined one- and two-match rows favor common in the
one-article column and ranked in the multiple-article column. Other rows and
individual cells describe its limits. Give separate signs by source spelling and
article. Include a sensitivity check removing the ten most helpful source terms
for each direction. No independence across these cells is assumed.

Check subsets where both choices have two or more articles in the complete
exchange history, then additionally where their counts are within a factor of
two. Separately check fresh immediate neighbors, strict original-to-target
spellings, at least one multiword term in the actual exchange, and revisions
dated January 2024 or later on paragraphs outside the original repetition
screen. Within the multiple-article column separate identical and different
four-word exteriors among the best examples. Because the development comparisons
showed sensitivity to single-page exchanges, also report the complement of the
two-or-more-articles restriction by subtraction.

## Hold both choices and the original term fixed

At a disagreement with one or two matching words, seek another disagreement on a
different article with **the very same X, common and ranked choices, and the
same winning match count**. Require one of the two disagreements to have one
best article and the other to have more than one. The total article exposure,
spelling and every static property of the alternatives are then identical. The
two held-out contexts can still differ in other ways.

Use a separate draw before consulting any outcomes. Order groups by SHA-256 of
the ASCII string "compare/x/common/ranked/matches", replacing the four labels
after the initial slash by the corresponding integer IDs and count. Within each
group, sort both lists of questions by SHA-256 of "row/index" with zero-based
index. In that order take the first qualifying pair, iterating one-article
questions first, without reusing either held-out article across groups. Repeat
the draw additionally requiring no reuse of X. Only article addresses accompany
the recorded predictions here.

For each member score +1 for ranked alone correct, −1 for common alone, and zero
for neither. Report the full three-by-three comparison and wins, ties and losses
for the multiple-article member, with net signs by X. Keep the matched sample
separate from the primary table even if small.

## Secondary comparison at equal coverage

On these same questions, record what would happen if one **retained common**
whenever ranked disagreed and had only one best article with just one or two
matching positions. This is the exact condition prompted by the development
inspection. Keep ranked in every other case. Record each choice before scoring,
using only the evidence above. No test outcomes, future article dates, spelling
screens on the actual target, or question pairs may enter it.

Report complete replacements and paired gains and losses over common, ranked and
the original two-neighbor rule at equal coverage on all questions, repeating on
the fresh, recent and unrepeated, strict and multiword subsets. A new expression
unavailable in training always counts as a miss. Use the same article and term
concentration checks as above. This comparison is secondary and limited to
reconstructing known changes, including changes of fact.

## Cross-check

Reconstruct the strongest matches using the
[separate implementation](../verify/README.md) on the 512 disagreements with
lowest SHA-256 of ASCII `audit/index` using the zero-based question index.
Reconcile the primary disagreements and all three controls against the original
writing tables on each of the five shared groups.
