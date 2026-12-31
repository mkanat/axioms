# How many exchanges are we actually counting?

The seven small-pilot successes came from just three articles. Several
overlapping answers can use the same exchange. The
[first development count](results/dev/exposure.tsv) also found more exact starts
than successful articles. Before reading the full donor associations, add this
follow-up on [the recorded sources](flanks.md).

For every proposed fresh six at cut p, let h be the number of positions written
before X. Record two kinds of paired identities.

- The receiving article and the donor training article.
- The **complete exchange locations**, including the receiving paragraph, first
  position of X at p + h + 1 and width of X, and the first position and width of
  Y in the donor continuation. If position six ends inside X, use the full
  proposed width. A later opening in the same paragraph can therefore get credit
  for the same exchange even with a shorter distance to X.

Count distinct receiving identities, donor identities and pairs, both among all
proposals and among correct ones. For each identify the largest number of hits
at one identity and the sum at the ten largest. A hit count conditional on a
correct first six is selected on the outcome. Also select the first proposal
with each identity before considering correctness or how many Masses the author
had left.

Finally take proposals in order and retain one if neither side has been used
before by a retained proposal. Reserve the article or position on both sides
even for mistakes or premature continuations. If an offer is skipped, reserve
neither of its previously unused sides. This gives a specific set with no
repeated articles or no identical exchange intervals, without using correctness
to choose it. The cases can still share subjects, related names or formulas.
Different exchange locations can overlap.

Run `python3 -m ai.training.prose.combined.checks.donors dev --pilot` after
[the other checks](reproduce.md). Omit `--pilot` for development or use `test`
for the final run. In `donors.tsv`, `pairs` keeps the first occurrence of each
pair. `distinct` uses the no-reuse selection on both sides but displays the same
counts of pairs before selection. The initial selections are made within each
indicated group separately.
