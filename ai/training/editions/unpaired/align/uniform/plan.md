# Are word exposure counts necessary?

The [main procedure](../plan.md) uses the number of passages containing a word
three ways. It gives more votes to less exposed words, requires two distinct
uncommon origins and divides the support for a word link by the two exposures
added together. How much of the change in recovered passages survives when we
remove all three uses?

The primary comparison here is the change in the number of correct reciprocal
passage selections from **first** to **second** on the new one and two
collections. Apply it also to the prior BBE and YLT collections as a pilot. Use
the two complete independently sorted training lists prepared for the main
study. Keep all rows, including repetitions. Issue choices for every method
before restoring addresses. This supplementary test concerns discovery. The
[main writing experiment](../../) has its own fixed training conditions.

## The variants

1. **First.** Match literal words only. Count one vote per matched occurrence.
   As in the main study, keep the highest number of votes possible in increasing
   order on both sides, divided by the total number of words in the pair.
   Recover the preferred path with the same tie decisions. Require two distinct
   matched words on each side, regardless of how widespread those words are.
   Keep unique reciprocal best choices.
2. **Second.** Observe proposed word partners between the matched origins just
   as in the main procedure, with equal distance to the corresponding start or
   end of the interval. Require support in at least two pairs. Choose unique
   reciprocal partners by the number of supporting pairs alone. Allow them
   alongside literal matches in a new search, with the same one vote per
   occurrence.
3. **Third.** Repeat once on the new passages, retaining the earlier word links
   and seeking new partners among the remaining unused source and target words.
4. **Topic, opposite, rotate.** Replace the second procedure's links with word
   links learned anywhere in a pair, learned at equal distances from opposite
   ends of an interval, or exchanged among the selected endpoints. The last
   method moves each target word halfway along the alphabetically ordered list
   of target partners, rounding down. All partners are now in one group. No
   grouping by frequency remains.

These six methods do use **repetition**. Three occurrences in the order
comparison can give three votes. Three different recovered passage pairs can
give a proposed word link three witnesses. The question concerns separate
per-word exposure counts. In particular, adding one-word passages cannot change
those six methods' recovered texts because such passages can never meet the
two-word requirement.

Two further controls isolate parts of the change.

- **Normalized** uses the same unrestricted first pairs. Restore only the
  exposure denominator for choosing word partners. Keep the unrestricted
  one-vote passage search.
- **Screened** uses the word partners from the main weighted and
  rarity-restricted discovery. Recompute these partners independently and
  require the identical set. Compare this unrestricted search to the main
  **flat** control. Only the restriction to uncommon origins differs between
  those two final searches.

Include the main first, second, order and flat selections for orientation. The
main order and flat variants give each matched word one vote while retaining the
uncommon-origin restriction. The main flat control uses the main second
procedure's word partners.

## Why the faster search gives the same result

Without the uncommon-word restriction a large fraction of all pairs can share
two possible origins. [The search](origins.cpp) keeps a bound for a pair
**within these two passages only**. Suppose x can match y. Count at most the
smaller of the two multiplicities of x and y. Sum this for all permitted
matches. Cap the result by the length of the shorter passage.

Each occurrence can participate in at most one match. For every possible x and
y, the number of aligned occurrences of those two words is bounded by the
smaller multiplicity. Adding those bounds may count an occurrence several times,
and the result also ignores order. Both relaxations can only raise the bound.
The shorter length is itself an upper bound. Divide by the total length to get
an upper bound on the comparison fraction.

Search from each side independently. For a query, try a greatest bound first and
keep checking every candidate that could tie or beat the best **eligible** score
so far. A bound below that score cannot change a win, loss or tie. Reconstruct
the path in the same orientation in both directions. Take the intersection of
the two sets of unique winners. On small inputs the program also runs the
[original search](../../../discover/passage.hpp) with every word eligible and
checks every selected index and every position. The
[synthetic tests](test_uniform.py) additionally use an exhaustive all-pairs
calculation written in Python.

## What we count

After every selection has been written, [check](score.py) the two projected
lists and every selected pair of full passages against the corresponding
independent indices. Use the common [adjudicator](../../recovery.py) to restore
the address key. A correct pairing requires both full wordings unique within
their respective inventories and the same address. Any ambiguous selection under
these reciprocal methods is an error. An exact duplicate on either side would
have tied.

Report all offered and correct counts and the number of addresses with unique
full wordings on both sides. Give both the denominator and the hit count for
each of three overlapping groups of those unique addresses.

- Fewer than two shared distinct words satisfying the **main** exposure test.
- Exactly one distinct shared alphabetic word.
- No shared alphabetic word.

Also count all word links, links shared with this experiment's second inventory,
correct pairs gained and lost, and incorrect pairs gained and lost. Compare the
first three methods to their immediate predecessors, with zero changes for the
initial method. Compare every substitute for the second procedure to the first.
Each main comparison uses its own literal starting point. Population and error
counts matter alongside the number recovered.

A gain here could arise from frequent associations between words specific to
these collections. The whole-pair and opposite-end procedures check how much the
particular positional restrictions matter. A successful match identifies an
editorial counterpart. Agreement of the underlying Meanings remains a separate
question.
