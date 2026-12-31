# Can the writer continue after that first word?

This check follows the [first-word results](continuation.md). Both the set of
anchors and the first choice for each of the two candidates are fixed. Here we
have seen the exact first-word counts and the earlier example traces. We will
check how long the agreement with the actual text lasts.

- Keep a Collection together. Take the first matched D offer from each candidate
  as before. Find the earliest occurrence of its two-word adjacency in D, the
  same tie-breaker that ordered the candidates. Keep up to four additional
  tokens following the proposed word in the same paragraph.
- Or change the origin again. For the first generated word, look for a triple
  with that exact word as the anchor in the same panel and a matched pair of
  offers for it. Repeat using the proposed donor on the proposed path and the
  alternative donor on the other path. Stop if a position cannot be supplied, an
  anchor is reused or five words have been generated. No proposal counts as an
  observation.

For each method report how many anchors can supply two, three and five tokens by
each rule, how many can supply both choices, and how often E continues the
anchor with that exact sequence. Keep punctuation and paragraph limits. This is
an exploratory check of a restricted way to infer a next position.
