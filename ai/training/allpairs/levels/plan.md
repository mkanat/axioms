# Plan before scoring

Use prepared Brown sentences and WikiText paragraphs, keeping punctuation and
folding case. Train on Brown and first 1,000 Wiki training articles separately.
Check code on dev, freeze before test, no tuning on test. These document splits
were already used in many studies.

For every six consecutive rows of one document take rows 1,2,5,6 as A,B,C,D.
Hide which of B and D followed A and C. Compare AB + CD against AD + CB. Every
row has the same role in either assignment, so scores additive in individual row
properties cancel. Only use windows where all four shown rows have at least six
tokens. Windows can overlap. Count skipped and evaluated opportunities. Deduct
no points for fluent alternatives beyond failure to recover the source. Ties get
half credit. Report paired changes, document directions and coverage.

Count each key in the actual joins and separately in the crossed joins on
training, a contrast of distances +1 and (+5,-3) at row scope. Crossed joins are
controls derived from real rows, never recorded as adjacent observations. Use
(actual - crossed)/(actual + crossed), zero if absent. Sum over keys and joins.
Count strict decisions and ties. Cross and match within the same source.

First use every ordered cross pair between the first and last three tokens of
each row, 36 per join. For each ordered Mass pair use exact flattened positive
distance as if joined, exact nested slots (Start or End with distance in each
row), or just row scope. As a matched control permute the six slot labels
independently per row for the nested index with fixed seed 59. Also compare on
common support by scoring a pair of slots only if its four alternative joins are
all represented for all four methods. Report retained slots.

Separately promote a whole relationship to a symbol. Collapse the cross matrix
to distinct matching Masses. Compare simple count, the count as one training key
and a triple of counts partitioned by occurrence in exactly 2,3,4 of the
displayed rows. Compare with the count of matches present in exactly two rows
alone. Include zeros. Record coverage of this transfer on trials where a Mass
shared in a candidate join was unseen anywhere in training. Repeat this family
with whole rows, allowing unequal token-pair budgets as a separate breadth
check. On both widths use a control assigning the four rows to roles by
independent random permutations (seed 83) in training for the triple table.
Distinct matching Masses are unweighted.

## Additions after dev, before test

Shared Mass counts were strong on dev relative to transferred word pairs,
especially over whole rows. Add paired comparisons between flat and edge
methods, then edge and full. Check breadth with each row reduced to the shortest
of the four lengths by taking equally spaced token indices including both ends
(round down). This equalizes pair opportunities within a trial.

On the unseen subset also isolate the effect of Masses absent from training by
scoring just seen and just unseen overlaps, paired with all. Check the sign of
the training difference in total shared counts at both widths to see whether the
training contrast identifies the direction unaided. The slot shuffles use seed
59 plus split index (0, 1, 2 for train, dev, test).
