# Was a new six already in the opening?

This extra diagnostic follows the development results. Two early examples of
newly recovered sixes, development requests 14273 and 5053483, had the answer
twice in the visible opening. Both were absent from all training paragraphs.
Distinguish those two facts before looking at the test results.

Keep every [grouping](../plan.md) and [support](plan.md) decision fixed.
Consider only exact recoveries of six real positions absent from training. For
each author six, ask the following questions.

- Did the complete case-folded sequence occur within the visible opening? A
  prior occurrence must end on or before the last visible token. Overlapping
  runs that need any hidden tokens do not count.
- If it did not, does the current paragraph also pass the existing overlap
  screen for exact matches and shared 32-position runs?
- Separately, if it did not, was the same six also absent from every preceding
  paragraph in the article? This stronger check concerns text the writer did not
  receive. Reset the history at each article boundary.

Report numbers of eligible openings, paired gains and losses, the number of
distinct recovered strings on either side of each contrast, article signs and
the first request of each type. The primary question is how many of the gains
and losses between `position_both` and `written_both` survive the visible
opening check. Also compare the unfiltered grouping rules, and verify the
absolute number recovered by the original position rule against the
[separate overlap audit](../../../overlap/README.md).

This measures novelty of an **exactly matched answer**. It does not require its
shorter Collections, its topic or its arrangement to be new.
