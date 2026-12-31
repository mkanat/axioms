# What can a supplied word inventory determine?

This is the next [planned question](plan.md). We now know the free construction
results. In particular, ranking unobserved word pairs by their supporting
rectangles gave fewer occurrences than expected after shuffling, even with line
endpoints fixed. In contrast, joining two observed pairs on a shared word did
better than the permutation control. This suggests testing the order of the
**same** words before claiming any general rule of placement.

Use the same held-out groups and running text throughout. Keep the study
separate from unprompted construction. The order tests can use the contents of a
held-out line as an unordered bag. The self-contained exchange tests can use the
stated competing arrangements. Neither may consult the true order to build a
rule.

## A score from signed positions

1. Start with one point per supported word adjacency, including Start and End.
   Also try matching just the last two EVA units against the next two.
2. Separately form columns from the boundary signs. For each column, count
   immediate placements and all the placements available in that line. If the
   line has n words, each directed pair of distinct occurrences has chance 1/n
   to appear consecutively after rearrangement. At an endpoint each word has the
   same chance 1/n of appearing there. Sum these expected counts over training.
   A net excess at +1 gives one positive vote for that boundary, a deficit one
   negative vote and a tie zero. Do this separately at widths one and two. Use
   the sum as the main position score. There are no fitted weights. Compare the
   separate signs and the effect of adding whole-word support.
3. Separately give a point for each observed position of the whole word from
   either end of a line. Also try combining this evidence with the boundary
   votes and whole-word support. A written line can reflect layout.

For each group, pool all line lengths with 3 through 10 movable words, also
reporting length separately. Test whole lines and the interior when both
endpoints are supplied. Give each distinct permutation equal weight. Measure the
fraction outranked by the original order plus half of ties. Record sole maxima,
tie-adjusted first places and the expectation of a uniform guess. Test the
spelling of the directions on lines disjoint by folio, also splitting by quire
and joining uncertain spaces as before. Report the exclusion count and any
additional lengths separately. Keep one vote per line, then check equal folio
weighting. Positions are evidence for order, not a label of correctness.

## Beyond one word boundary

- Match two appearances of the exact same middle Mass or Collection on a
  held-out folio. Exchange the right neighbors. This preserves **every**
  adjacent word pair in the two windows taken together. Can the outside
  relationship distinguish the assignments? Use windows within a line as a
  stronger control, excluding overlaps. Compare whole words and the two boundary
  widths. Separate support at the actual displacement from simple co-occurrence
  somewhere in a row. Do not call pairs of overlapping trials independent
  replicates.
- Restrict exchanges within lines to words matching at the first and last signs.
  Compare exact neighbors with preferences transferred from other uses of the
  same words and their interchangeable parts. Include a stricter two-sign match
  where there is evidence.
- Look for short, reusable changes on the left or right of different hosts. With
  a pair of hosts held fixed and alternative endings or beginnings, assign two
  different neighbors to the two forms. Use the direction of the difference in
  neighboring positions on other hosts. Compare the direction for a specific
  change to what one can infer from the outside signs. Test final y separately.
  Keep same-folio comparisons distinct from pooling. Avoid using the tested
  forms as demonstrations of the change.
- For a possible phrase, align one or more outside origins to place a Collection
  where another Collection fits. Compare against taking just the component
  placements. Check the amount of evidence as well as the successes.

These tests concern transfer of observed roles. Even perfect assignment would
leave the concepts represented by the words undetermined.
