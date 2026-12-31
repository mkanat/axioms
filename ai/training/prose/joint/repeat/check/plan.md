# Reconstructing repeated-origin decisions

This checks the [repeated-origin plan](../plan.md) and its implementation. The
initial rehearsal coverage totals were already known when this check was
designed.

- On tiny tapes, inspect every training ending and every possible shared width.
  Check results against an independent reader using fixed intervals and against
  the C++ writer. Include repeated X at three positions, accidental reuse of Y,
  End, cross-paragraph contacts, differing and repeated donor pages and an
  appended X from the earlier transfer rule.
- In the rehearsal, construct every opening from its visible positions. Rebuild
  literal ballots, the last-free placement and the first confirmed whole
  transfer per article. Append the proposed sequence through its first marked
  return, regardless of author agreement. No saved vote supplies a decision.
  Compare every field with the writer's packed ledger in order, including every
  omission and coverage count.
- For a larger development run, check membership and coverage on all records.
  Identify first confirmed transfers independently of the repeated-origin ledger
  from the accepted whole transfers. Sample the midpoints of 32 equal count
  bands within each of four groups, in ledger order. Use article-sampled
  openings, unknown-X openings, generated starts and records with a nonempty
  additional ballot. Keep duplicates only once for replay. These are checks of
  implementation and include a deliberately enriched control group. Recount the
  chosen votes as in the rehearsal. For the largest literal-only votes use the
  shared [catalog reader](../../recur/check/sample.py) with its documented
  1,024-site threshold. Check both elected suffixes and report any dependence on
  the common catalog.

The checks use the earlier [one-difference reader](../../gap/check/README.md),
[marked ballots](../../exchange/check/votes.py) and
[realignment reader](../../recur/check/README.md). The training table and the
visible prefix are the only evidence passed into a requested alignment.
Comparisons to the author's words belong to scoring.
