# How the productions work

These are operational choices for [the study](plan.md). We inspected the shape
of the training lists on the first split before computing hits. In particular,
independent signed positions admitted `yy` at the top of one word list and the
most supported path through the pairs repeated `chol` eight times in succession.
We added a contiguous triple check and a separate whole-matrix construction to
probe those problems. The [forecast digests](forecasts.sha256) fix the lists
used for scoring.

## A missing join

Make a row for each left part and a column for each right part. Inside a word,
use **every** division into two nonempty strings of EVA units. At the next level
use consecutive whole words inside a line. The cell is the count of the join. At
either level an observed join is an ordered Collection.

| Left / right | b    | R       |
| ------------ | ---- | ------- |
| L            | seen | propose |
| a            | seen | seen    |

Aligning on b shows that L and a occupy the same slot to its left. Can L also
occupy a's place to the left of R? We can ask exactly the same question from the
other side by aligning on a. Each distinct inner join `a b` completing three
corners counts once. This is an application of
[alignment by Mobility](../../../symbols.md#alignment-by-mobility) with both
left and right origins. A shared partner supplies evidence, never a logical
implication.

Require L and R each to have at least two observed partners on its own side to
favor reusable parts. Skip anything observed already. For each output keep its
best score across possible cuts. Break ties by descending literal output.

| List      | Support for the proposed L R                                                                  |
| --------- | --------------------------------------------------------------------------------------------- |
| frequency | Product of L's left and R's right occurrence counts. No common witness required.              |
| partners  | Product of their numbers of different partners, requiring at least one three-corner witness.  |
| exchange  | Number of three-corner witnesses.                                                             |
| positions | Partners with the position check below.                                                       |
| both      | Exchange with the same check.                                                                 |
| local     | Within a word only. Exchange requiring every consecutive triple, with Start and End included. |
| strict    | Within a word only. Both and local together.                                                  |

The word position check requires every pair of signed placements in the word,
including distances to both ends and the distance between the ends. For a pair
of words, require the last two signs of the first and the first two of the
second to occur together across one space. A shorter side contributes all its
signs. This reuses the [pilot](../grammar.md).

## Reuse

**New words in pairs.** Take the first 1,000 strict proposals. For a winning
split L R of each new word, look up all words starting with L at such a cut and
all words ending in R. Call these the two sets of donors. For a neighbor on a
specified side, count how many distinct donors from each set have been observed
with that neighbor there. Multiply those two numbers by the proposed word's
witness count. Keep the best score across winning cuts. Compare against the same
word score times the neighbor's frequency, with and without the requirement that
both donor sets supply that placement. The neighbor is always an observed word.

**Three words.** Join A B and B C on B. Use observed pairs and up to 10,000
pairs from the both list. Keep separate lists using zero, one and two proposed
pairs. Require a new triple. Rank by the product of the two supporting counts,
using occurrences for observed pairs and three-corner counts for proposals.
Compare with the product of three word frequencies on the same inventory. Also
try requiring C at +2 from A somewhere in training.

## Complete lines

Use seen lengths of at least three words. The [path constructor](walks.py)
starts with an attested first word, joins pairs at a common word and finishes
with a witnessed last word. Use three lists in turn.

1. Only observed pairs.
2. Also allow the first 10,000 both proposals. Require at least one of them.
3. Also allow the first 10,000 placements of new words by the donor rule.
   Require at least one of these placements. This requires compatible neighbors
   on both sides of a new word because all line endpoints are observed words.

Within each length, take the product of the numbers of witnesses for the first
position, each edge and the last position. Count a proposed link once. This
counts independent choices of supporting occurrences, which can reuse the same
source occurrence. Ties take ascending word tuples. Discard known complete
lines. Interleave lengths by repeatedly taking the largest training count
divided by one plus the number already emitted at that length, breaking ties in
favor of shorter lines. Each length has an exact ranked enumeration by merging
the lists of possible suffixes for each next word.

The **recognizer** instead allows all rows up through each step, including
earlier steps. Count the distinct paths, irrespective of rank, by adding the
numbers of ways to reach each next word. Once a directed pair is present it
contributes just one transition. As an extra restriction require every word at
its prescribed distances from both ends. No new spelling can pass that extra
check.

**Change a row using all origins.** Use the [full signed matrix](matrix.py) of
words, Start and End. Start from every observed line of at least three words. At
each slot, intersect the columns from **all** other positions. Try every
different occupant in the intersection. Repeat with the resulting lines, leaving
the original matrix fixed. Keep the first three layers of new rows, removing all
earlier rows at each layer. Rank within a layer by number of distinct parents
one step closer to training, with descending literal ties. An admitted row can
be unreachable by these steps if no path leads to it.

None of these constructions needs a test length, template, prefix, word list or
success signal. Each can overgenerate. The bounds and orderings are ways of
comparing them under finite output budgets.
