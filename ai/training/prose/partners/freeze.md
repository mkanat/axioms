# Decisions for the separate article test

The [initial plan](plan.md) and [original ballot definitions](ballots.md)
preceded the full development measurements. The pilot was used to design the
setup. The [development results](development.md) led to a support criterion for
writing, an additional matched control and a further test of constructing a new
continuation.

## Primary question

Use [the agreement procedure](agreement.md), in the stated order, with the
standard sample of up to 32 articles per spelling per half. Keep the ordinary
one-occurrence vote by column anywhere the procedure makes no change. Use exact
first positions including End on **all eligible cuts** as the primary comparison
to that literal writer. Report coverage on all cuts. Separately report real runs
through two, three and six positions, alphabetic firsts, articles and overlap
restrictions, and the subset of new placements chosen **after** all ordinary
candidates had competed.

To identify the contribution of partner evidence in that writer, compare against
skipping the second stage and replacing its observations. Keep the rotation,
reflection, equal-size donor selection and the
[matched alternative spelling](matched.md). The main draw in that last
comparison is draw zero. It uses the same training count, sample size per
article half and unobserved final pair. Also report the simple two-sided ballot
with its common fallback and the separate restriction to alphabetic followers
never observed after either spelling.

## Other questions

Keep the entire initial study. In particular, compare repeated alignment to the
same familiar-placement vote without it on their common support. For the two
alignments in succession, compare with dropping the second condition on the same
openings. Keep the controls for available donor counts, frequency, ties,
repeated openings and the ten distinct articles. Repeat the smaller sample sizes
with unchanged choices. The two-position literal ending is a separate
diagnostic.

For [construction](construction.md) compare the specified re-entry and switches,
including new six-position proposals, on both starting populations. The original
exchange and these construction trials are experimental. They do not replace the
chosen writer, regardless of their test outcomes. The [examples](examples.md)
are selected illustrations from development.

The [first manifest](before.sha256) records the original sources and plan. The
[test manifest](freeze.sha256) also includes all later experiment sources, the
development tables and the settled comparisons. Check both from the repository
root.

```bash
sha256sum -c ai/training/prose/partners/before.sha256
sha256sum -c ai/training/prose/partners/freeze.sha256
```
