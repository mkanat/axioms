# Replication protocol before scoring

The [Brown placement comparison](../collections/README.md) suggested using
longer pieces helped even when their first and last tokens matched. Filtering
pieces by a recurring binary tree hurt relative to exhaustive spans. Evidence
rarely differed between testing neighborhood diversity at the root alone and
throughout the tree. These findings motivate a larger replication. Other
projects have used the prepared WikiText splits.

Use prepared WikiText-103, casefolded including punctuation. Reserve the final
1,000 training articles as a separate replication sample. Exclude them from all
lookup counts and discoveries. Use all 59 official test articles in a separate
report. Run on complete consecutive training articles, stopping after reaching
one million tokens, ten million, or all remaining articles. Use dev for
implementation checks only. No changes based on scores.

Repeat the [Brown protocol](../collections/plan.md) independently within each
article, using paragraphs as rows. Both fills must come from different rows of
that article. Reset the seeds for each article and condition. Reuse the original
pairing and scoring code including all controls. No change to permitted widths
or the lengths of matching offsets. Count exact occurrences and resolve all
necessary cuts on demand. Compare a small index against eager closure. Report
aggregate half-tie credit and matched gains and losses against Tree, equally
weighted article scores and signs (Tree higher, equal, lower) among articles
contributing comparisons. Keep the same trials across scales. Include the subset
without either original full fill touching a true neighbor, which can change
with training size. Count how often checking all children removes any evidence
beyond checking each root. Report article coverage even when opportunities are
sparse. The units are article IDs, without assuming independence of topics or of
overlapping trials.

## Post-hoc screen during the additional sample

After the official test and when the original run on the reserved articles
encountered a nearly duplicated article, we compared whole casefolded paragraphs
with the largest prefix. Any exact match disqualifies the entire article from a
supplementary screen at every scale, leaving 781 of 1,000. This changes the
evaluation population. Keep the frozen pairing and scoring code and the separate
official test.
