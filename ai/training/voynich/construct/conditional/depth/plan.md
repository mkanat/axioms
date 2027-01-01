# How much does a common occurrence add?

This is an exploratory extension of
[the position matrix](../../../../../symbols.md#4-combining-the-matrices).
Earlier related scores on these texts are known. This plan precedes scoring. Use
every panel of the five natural English excerpts, full Brown, EVA and joined EVA
from the shared loader. Keep supplied token identities. A row is one unit and a
token index within a row is one occurrence, even if the Mass repeats. The four
origins are at offsets −2, −1, +1 and +2 from the center. Train on every
available offset including near edges. Only ask questions with all four origins
visible. Do not add boundary symbols.

## Questions

Order training Masses by decreasing count with SHA-256 of UTF-8 Mass breaking
ties. Pair adjacent entries disjointly, skipping the current one if its count
exceeds twice the next. This gives each familiar Mass at most one rival fixed
before consulting held rows. Ask which member has the recorded relationship to
the four origins. Count each distinct held relationship once per fold. Exclude
cases with an unfamiliar or unpaired center or where both answers occur with
those origins in held text. Report these counts. Origins can be unfamiliar. No
utterance is constructed or judged. A preference against the recorded
relationship is an error in discrimination. It cannot establish invalid
Mobility.

## Rule

Score each candidate at depth d = 2 through 5 by the number of subsets of d − 1
visible origins witnessed at those offsets **together** with that center in one
training occurrence. Use a sparse recursive matrix, restricting the next matrix
to occurrences surviving each cell, with a canonical order to avoid duplicate
votes. Compare larger support first. A tie retains the previous decision,
starting with abstention. Repeat as a sensitivity check using the sum of witness
counts at each depth to resolve equal support before falling back. Hold
questions, candidates and training fixed throughout. Check the entire vector of
subset counts against direct inspection on a deterministic sample per fold and
exercise synthetic cases including repeated Masses, edges and lost joint
information. Measure index size and work per depth separately from scores.

## Criteria

Count decisions, abstentions, newly resolved ties by correctness, reversals in
each direction and net credit, both against the preceding depth and against
pairs. Award one for the recorded relationship, half for abstention, zero
otherwise. A descriptive win requires positive net credit across all eligible
questions. Also check the subset lacking a complete five-position training
witness for either candidate, so retrieval can be distinguished from partial
transfer. Report variation across the five disjoint English samples, separately
from full Brown which reuses them. Show variation by held panel for each reading
of the manuscript. Folds share training rows and questions can share positions,
so avoid independent-trial intervals. Use the whole available set to maximize
changed decisions and flag small numbers of changes.

Before scoring, add two harder subsets of these same questions. Require the
exact same set of individually supported origins for both candidates, with at
least two supported (enough for triples), or with all four. These distinguish
gains among equally licensed candidates from revisions when different pairs
already supported each candidate.
