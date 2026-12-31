# Does the proposed offset carry information?

This additional check follows the [placement design](followup.md). It was
specified after generating both vote files and learning their numbers of returns
on development, before scoring the placements.

Consider only full proposals X with six ordinary positions available. Ask
whether the proposed start h places X correctly, allowing several correct
starts. For each width and separately for first and subsequent paragraphs keep
two lists. One contains the proposed starts. The other records, at each possible
start, whether this placement would recover X.

If we shuffled the proposed starts uniformly within one group, what would the
expected number of correct placements be? At each start multiply the number of
proposals there by the number of placements that would be correct there. Sum the
products and divide by the number of observations. Sum these expectations across
all groups. This comparison keeps the actual frequencies of each proposed and
correct position.

Also give each group its most favorable fixed start in hindsight. Count the
largest number of correct placements in any single column. In a tie compare
paired gains and losses to the earliest of the tied positions. Both checks use
the answers at scoring time. Neither is a proposed writer. The uniform
reassignment comparison describes the importance of matching offsets to
individual contexts. It is not a test of statistical significance.

Report all full proposals and the first proposal per event or per article,
following the original convention of selecting the first **before** requiring
six tokens. The first event per position and width is the principal comparison
here. Cross-check the placement counts with the separate implementation and also
report one-token and wider X separately.
