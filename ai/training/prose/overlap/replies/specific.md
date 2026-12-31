# Distinct new completions

An exact six-position answer absent from both training and supplied prose still
might occur repeatedly among evaluation articles. After seeing the development
ledger totals for the first two batches, count those exact matches by distinct
answer text, article, and answer-article pair. Keep every ledger separate.
Require all six author positions available and compare the exact IDs in order,
using the shared case folding and including numbers and punctuation.

Also count matches after removing overlaps in the positions answered. Read in
article order, keep the first exact match, then skip starts inside its six
positions. Repeating this first-ending rule yields the largest number of
disjoint intervals of equal length. Count separately matches with six alphabetic
Masses and those in paragraphs clear of long matches.

For each ledger, group its unsupplied replies by the largest width where every
contiguous piece has a witness in training. The six together have no witness by
definition. Include the number of proposed answers, cases with six real
reference Masses, cases with the reference six absent from training, and exact
matches. Recheck every exact match by searching directly from the start of the
article through the end of the visible opening. Distinctness and the width
breakdown describe reuse. They have no role in choosing an answer.
