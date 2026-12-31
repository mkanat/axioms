# The same placement with different freedom to move

The [paper](../../../../../../symbols.md) uses the **set** of positions, then
changes the origin. The [three-position check](../plan.md) asks if a candidate
occupies a specific observed position. What if both candidates pass that check?
Look at the other positions they occupy, using the same ordered three-Mass
observations. This follow-up was specified during the search, before seeing
which candidate the triple checks favored. It changes no writer.

## One shared observation and three questions

For a previous pair X, Y in reading order and a proposed next Mass C, suppose
the three Masses were observed together at these exact offsets.

| Mass     |  X |  Y |  C |
| -------- | -: | -: | -: |
| Position |  0 |  m |  d |

Use the ten pairs among the last five visible positions. In each triple X
precedes Y, which precedes C. Their outer span is at most five. Keep X, Y and C
in this order in every question.

1. Hold **X and Y** fixed. What other positions does C occupy after them? Read
   all triples with that same m.
2. Hold **X and C** fixed. What other positions does Y occupy inside them? Read
   all triples with that same d.
3. Hold **Y and C** fixed. What other positions does X occupy before them? Read
   all triples with that same d minus m.

One training occurrence must support each claimed position, including every
specified Mass. Different positions can have different witnesses. Order and span
bounds remain fixed. Count each other position once, however many times it was
witnessed. Over the ten pairs there are exactly 20 other possible positions for
each of these three questions, besides the ten original observations.

## Holding the available evidence equal

Use exactly the five earlier first-position samples. Both alternatives have the
required signed relationship to every visible Mass. The two written answers
disagree in the first position. Each sample conditions on all three sixes being
complete. No new search of training text is required.

- A shared triple has a witness at the required offsets for **each** proposal.
  Ask about alternatives on the same shared triples for both answers. Keep
  comparisons with at least one shared triple.
- The **same** panel additionally requires the same yes or no at every one of
  the ten requested triples. The **all** panel requires ten positive answers
  from each candidate.
- For each panel also require identical sets of observed signed positions, from
  minus five through plus five, for each candidate relative to each of the last
  five visible Masses. This holds every individual Mass position check fixed for
  all three origin choices. Relationships of X to Y are automatically the same.
  The main strict panel combines this restriction with the same ten triple
  decisions.
- Within the strict panel also keep the lexical subset, the subset with
  contiguous triple support, the earlier one-per-article selection and shorter
  literal alignments.

Sum the counts of other positions on the shared triples, separately for each
choice of origins. Also compare how many shared triples admit no other position.
A check of set inclusion separates strict subsets, identical sets, strict
supersets and incomparable sets. The position of each tested origin is part of
its identity, so repeated Masses can supply more than one question.

Report both writers' results separately, with ties. When exactly one proposal
agrees with the author, is it freer to move, or more fixed? Compare both
directions, including the cases where one answer is favored because it occurs in
many more places. Equal signed position sets need not supply equal numbers of
witnesses. Every comparison concerns observed positions at this span. No choice
between greater freedom and greater restriction is assumed.
