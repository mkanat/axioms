# Before scoring

Use the shared Tatoeba train utterances and no other source for discovery.
Earlier studies used this split, its test text and the English dictionary on
other tasks. No held-out scores here have been inspected. Freeze predictions
before opening test and dictionary. Both external checks are descriptive and
reuse words heavily.

## Predict unasked-for observations

Case-fold, retain punctuation in place. Examine every consecutive alphabetic
triple A x B with A different from B. Each ordered frame A B owns the set of
observed middle Masses. Split spellings by a stable hash bit. For each half use
all frames with both endpoints in that half as targets and frames entirely in
the opposite half as donors. This keeps endpoint vocabularies disjoint. Use the
128 most frequent middles for transfer, restricting targets to a single observed
middle x (including before projection) in this list. Report coverage.

Propose one new middle y at every such origin with at least one other listed
middle observed separately after A and before B. Keep the full list of
admissible middles fixed. Compare

- direct marginal product of the two bigram counts divided by middle frequency,
- number of donor frames hosting both x and y, normalized by donor frames
  hosting y (x is fixed),
- that fraction times the direct marginal score, the primary rule,
- the same product reversing the donor endpoints for y only,
- the same product using only separate left or right endpoints as donors
  (average of two conditional fractions),
- the direct score times the fraction of all donor frames hosting y.

Resolve zero transfer evidence by direct score, then lexical order. No proposal
enters any observed set. Score each distinct proposal once if confirmed verbatim
in Tatoeba test. Report gains and losses against direct, test opportunity,
single-occurrence training stratum, and crossed assignment on disjoint eligible
pairs of frames with exactly one eligible answer each in test. Require both
answers available at both, compare products of the two scores for straight
versus swapped answers, sharing ties equally. Greedily pair in stable hash order
without reusing frames. The crossed check supplies answers.

## Check relation type independently

Save all same-half frame sets and each endpoint's separate immediate neighbors
before consulting the English entry index. Compare disjoint ordered frames
across halves. Use synonyms, antonyms, coordinate terms and directional hypernym
and hyponym links from unmarked entries and links, including entry and sense.
Mirror links with the inverse kind. Require a unique kind on a frame. Report
ambiguous and uncovered counts. Dictionary silence is inconclusive.

For an automatic comparison, consider **every** cross-half match on at least one
exact middle, counting each frame pair once. Among matches with unambiguous
labels on both, report same-kind rate versus all labeled cross-half pairs, also
within one occurrence each. Break out kinds. Inspect direction by reversing one
frame. For a supplied comparison give one frame per kind in each half, two kinds
per trial. Independently order each list by hash, zip to shortest within each
kind contrast, require eight distinct endpoints. Compare summed Jaccard overlap
of middle sets for correct and swapped assignments. Compare the same score using
only left and right neighbor sets separately, the reversed order for one side,
and the ratio of smaller to larger frame count. Include ties, paired changes and
individual contrasts, especially synonyms against antonyms.

For coverage count every automatic match by union of opposite-frame postings.
Also compare same-kind count on the checkable matches with the expectation if
second labels were permuted across those matches, preserving both label
histograms. This accounts for the overrepresentation of broad kinds among the
selected matches. It supplies no independence or significance guarantee.
