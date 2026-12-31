# What if every shared spelling can propose an answer?

All fourteen [direct votes](direct.md) start from the same distinctive spelling
or adjacent pair. An introduction can fail the search even when it shares
numerous common words with its counterpart. Does the cutoff contribute to the
outcome? This extension repeats the Simple→ordinary comparison _without_ the
incident-page limit. I chose the extension after the direct calibration and
development results and before seeing any unrestricted counts or either final
sample.

Keep the same two projections, limited to 96 positions, the full training and
current piles, the same independent tie order, and the same active Simple
question mask as in the [placement comparison](positions.md). Record all choices
before checking the corresponding articles. Use every shared lexical spelling or
adjacent pair, however common. A candidate sharing no words cannot have a
positive score under any of these methods and can be omitted without affecting
the decision.

Reuse these measurements, in the order specified by the
[direct comparison](direct.md).

- `bag`, `start`, `numbers` and `uppercase`, now without having to share any
  distinctive origin to be eligible.
- `pair`, `origin_count`, `anywhere`, `seldom` and `places`, now counting
  **all** distinct singletons and adjacent pairs. The sum of the two document
  counts can exceed 128. Favor the smallest such sum, preserving the earlier
  relative order of rarity.
- `single`, counting all distinct singletons before their rarity. Its first
  comparison is identical to `bag`. `positioned_singles` checks displacement
  after these first two comparisons.

The primary contrast is the unqualified `bag` count against `bag` with candidate
admission by distinctive origins. Also compare the main `places` vote with and
without the restriction, the effect of displacement among the unrestricted
candidates, and changes in coverage and confirmed choice. Report the number of
known articles outside the earlier candidate list that are retrieved now,
including those made reachable solely by common occurrences. Preserve all
earlier ties and abstentions in the paired comparison and count their gains and
losses.

This supplementary test uses no reverse query and no feedback from the
assessments. The [expanded pool](open/README.md) addresses a different question
about substantially more alternatives. No claim about the unrestricted
comparison extends to those five million additional articles.
