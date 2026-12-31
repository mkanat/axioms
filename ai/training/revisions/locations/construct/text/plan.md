# Can the written answer be certain when its positions are uncertain?

This is a secondary test after the development results of the
[construction](../README.md) and [cross-page](../observations/README.md)
comparisons. A development question prompted it. Two commas surround a word in
the earlier paragraph, and one comma survives in the later prompt. One alignment
can insert the word and a comma after the surviving comma. Another alignment can
insert a comma and the same word before it. Both produce identical text.
Requiring agreement on the **gap** misses the common answer.

[Similarity from Symbols](../../../../../symbols.md#alignment-of-collections)
allows a sequence to act as a Collection. We use the words between two shared
origins as that sequence, and ask whether the earlier and visible observations
determine its complete Mass despite uncertain correspondence of its positions.

## Observations

Use the four existing first-paragraph presentations in the
[construction experiment](../plan.md), keeping each separate. Reuse the original
local positive integers and already issued proposals. The writer has no target
length, omitted positions, expected answers or page labels. Require every
possible transfer on a greatest alignment when considering what that alignment
would have written.

1. Retain every greatest ordered alignment. A pair of positions which every
   alignment contains is a **fixed origin**. Include Start and End. Consider
   each interval between consecutive fixed origins. If the visible coordinates
   of the origins are `b` and `j`, assign to the interval all possible
   insertions in gaps `b+1` through `j` inclusive. Never repeat an endpoint.
2. For each interval, compare the **complete ordered words** written between the
   origins by each greatest alignment. If all alignments agree, use those words.
   The positions used for this decision can be represented by the first path. If
   the words differ, insert just those runs on which all paths agree at the
   exact gap. Combine the independently written intervals.
3. This is the **primary comparison in the supplement**. Count exact whole
   paragraphs gained and lost relative to the previous requirement of agreement
   at each gap. The main presentation conceals individual occurrences, about one
   eighth of the positions. Report the subset where both simple copies fail, the
   unchanged and changed pages, the intact presentation with no omissions, the
   spelling families and the blocks of four as separate diagnostics.

## Controls

All controls use the first path when their condition holds, and require exact
agreement at each gap in the remaining intervals.

- Demand identical text on the **entire paragraph** before promoting any
  interval.
- Demand the same **number** of inserted words from every path within each
  interval. The spellings might differ.
- Require that every visible position inside the interval has an earlier partner
  on a greatest alignment. This condition implies agreement in wording, since in
  that case the interval recovers the earlier text exactly.
- Compare the complete interval texts from just **two** paths, the first from
  Start and the first from End, still using the same fixed origins as all
  methods.
- Retain the original first path, conditional copy and exact agreement at each
  gap as references.

As a separate combination, apply the original
[training rule](../observations/plan.md) to the promoted interval output. All
proposed insertions are a subset of the first path. Reuse only the previously
issued decision for that first path, allowing a withdrawal at its particular
gap. Keep the original training decisions on per-gap agreement and on the first
path as controls. This combination fixes the first path as a source of
individual training queries. It need not remain unchanged if that path is
reversed.

## Audits and reading

Count pages with multiple greatest alignments, a single required insertion
count, a single completed text, and their intersections. Count cases where the
entire passage has one possible text but several coordinates of insertion.
Measure the exactness of that text. A unique answer within the procedure may
still reproduce the wrong wording. Compare the outputs of whole paragraph
agreement, interval wording, count, embedded positions and the two selected
paths, including cases where they differ.

Independently enumerate short inputs with arbitrary repeats. Require invariance
of interval wording under reversing both inputs and reversing the output for the
main rule. Confirm the local and complete count checks against the original
required count sets and verify the proposed gap and first outputs against their
earlier records. Compare the rescored reference methods with the original
counts. Use development for checks and the untouched test first paragraphs after
all procedures are fixed. No changes to the original comparisons are permitted
by this supplement.
