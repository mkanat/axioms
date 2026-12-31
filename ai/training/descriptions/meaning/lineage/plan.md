# Which choices needed a changed origin?

This is a read-only check of the [discovery](../discovery.md) and
[writing](../write/plan.md) plans. A first election at the second or third
comparison does not establish that the newly elected pair itself received any
new evidence. Its rival could have changed. Even gaining support in an
arrangement can move a pair to another arrangement with fewer articles. The main
ballot first counts different origin identities when choosing the arrangement,
then uses the articles in _that_ arrangement for the comparison between rivals.

I specified this finer breakdown while the first two alignments of the full
discovery had run. At that point the full run had not yet elected on A and B
together. We already knew that A alone had elected 2,168 partners for realigning
on B and C. We also had the development rehearsal. The audit changes no part of
the election, the observations used in writing or the subsequent count of
confirmations on R.

## Independent cases

Consider all final choices. [Read](trace.cpp) every earlier observation,
including a solitary literal alignment that would have dropped out of the direct
ballot. For each interval pair distinguish

- the number of different articles with a literal placement, including **none**
  and **one** separately
- new positions using origins from A and using the qualifying additional origins
  from B
- placements on pages where no alphabetic Mass occurs in both rows, and the
  stronger case where the two rows share no Mass at all
- which of the 16 arrangements have ever been observed for this exact
  correspondence, separately for each round.

A placement can be new even when its article has been used for a different
placement. A direct absence here means absence from the literal alignments in
the stated search range. It does not require the two intervals to have never
appeared on the same article. The joint article counts test that separately.

## Holding rivals fixed

For one final choice, leave _every other_ pair's evidence as in the last
election. Now ask whether that one pair would remain elected with

1. its literal observations alone
2. all its observations other than the additional ones from the last iteration
3. its changed-origin observations alone
4. only its changed-origin observations from articles with no shared Mass
5. all observations except those from articles with no shared Mass.

Recount the qualified pages, origins, arrangements and literal thresholds under
each removal. Keep the two opportunity counts. Require the renewed score to beat
every other final candidate competing at either endpoint, retaining rejection of
ties. Confirm that the full evidence recovers all final winners. The earlier
comparison had already fixed the inventory of origins. Treat this as a test of
the evidence needed to elect that partnership _given all those other
alignments_. It does not resimulate what other origins could have been available
in a different training history.

For the first question, a failed re-election indicates some changed-origin
evidence was needed for the pair itself. A pair that was absent from the direct
election but survives this removal instead owes its changed standing to its
rivals. The second question isolates evidence at the last step. The third and
fourth ask about sufficiency of the changed-origin evidence, and the fifth about
the necessity of disjoint pages given the other evidence.

For each group, count which pairs are observed in R on new literal origins and
at the elected displacements. For writing, measure success in these groups on
the separate released articles. If a group is very small, use the actual
numerator and denominator and inspect the cases before interpreting its rate.
