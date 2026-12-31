# Does a shared topic explain the new placements?

The [first assignment study](signed.md) can match a word about one subject with
a word about another. A successful transfer might identify a topic without
recovering the position that word occupies. After seeing calibration on the
original questions we add this control. Keep the exchange tables, chooser and
the six-position writer fixed.

## Two placements from one introduction

Use +1 as the main distance and -1 as a separate check. Keep the original pool
of distinct unseen placements at those distances. As before, take the first
occurrence of each distinct Y, z and signed distance in the evaluation file.
Consider each unordered pair whose occurrences are in **the same introduction**.
Require both origins to have the same width and both occupants to have training
occurrence counts in the same power-of-two band. Require disjoint spans
including the occupants. Apply all the original exclusions. The two Y phrases
must differ, the two z words must differ, neither word can appear in either Y,
and none of the four possible placements can have a training observation in
either edition at that distance.

Choose one legal pair uniformly at random per introduction and distance.
Enumeration before sampling helps with the smaller pool on one page. A paragraph
can be used at most once on either side of zero. Shuffle assignments and
withhold both their values and the page text from the
[unchanged chooser](assign.cpp).

## Keep all four uses and change their competitors

Pair the resulting questions at random within the same direction, width and
occurrence band. Each such comparison contains two pages with two uses each.
Randomize the order of the two uses within each page. Exchange the second use
between the pages. This leaves two new questions with one placement from each
page. Keep a comparison block only if **both** new questions meet all the
exclusions. Leave unpaired questions and rejected blocks in the original
same-page trial. Do not try another pairing. Report the retained same-page
questions again next to the two-page questions. Both conditions in this last
comparison have the same observed uses in their entirety. The competing
assignments change.

## What to compare

On the same-page +1 questions in Simple, ask first whether the new position at X
helps when other nearby positions at Y tie. Count wins, ties and losses for each
round, reversed sign, displaced position, changed partners, the displaced
learning rule and exclusion of all donors paired with Y. Give ties half credit.
Keep the result for X alone and the two matched groups as diagnostics. Report
both editions and keep the different-title cohort separate. A shared
introduction restricts topic. It can still describe several entities, use
different registers or contain graded clues to word class and Meaning. Small
samples may leave this check unresolved.
