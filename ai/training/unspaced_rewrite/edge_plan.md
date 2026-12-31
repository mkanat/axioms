# Does an apparent word travel inside other units?

This is a follow-up to
[revising the cuts](checks.md#which-cuts-should-come-back-from-the-exchanges).
We inspected the original **test** errors. Many disagreements involved spellings
ending in `ing`. Simply leaving such units intact almost erased the small
advantage of exchanges over adjacency on that test. We also knew that the
earlier [inner split](checks.md#a-separate-test-of-the-two-ends) favored
adjacency on whole words.

## Development and choice

As in [Similarity from Symbols](../../symbols.md), change the origin. Given a
proposed cut `AB` → `A B`, align units at their starts and look for `A`. Then
align on their ends and look for `B`. Count copies as full units separately from
copies at those edges of **other, longer** units. If a piece appears
overwhelmingly inside larger units, the initial divider may have mistaken a
frequent fragment for a whole word. Keep the original unit when the sum of those
two internal counts exceeds three times the sum of the two whole counts. Omit
the unit being divided from the internal counts. Count occurrences in inferred
training units throughout.

We tried limits of one and three on the original development split. Three comes
from the earlier fragment rule. We tried comparing the two counts separately,
requiring one side or both to pass, and comparing their sums. Using the sum with
a limit of three had the best whole-word F1 for each source of cuts. The
**frequency rule** using the more common fragments in place of exchange evidence
looked especially interesting. Its original development F1 rose from 77.14 to
78.70, against 77.37 initially.

## Hold out new components

We set this comparison before scoring the new folds. Begin with the 1,313,139
training rows from the earlier inner split. Those rows contributed to earlier
training counts. Exclude every earlier evaluation row. Hash `unit-edges-` and
the decimal component ID with SHA-256. Remainders 0 and 1 modulo 10 select two
new panels (called `dev` and `test` on disk). Both are evaluation panels.
Rediscover all original positions and exchanges in the remaining eight tenths.
Use no input spacing to propose cuts. Repeated phrases, contributors and
individual words can still span the splits.

For the three existing sets of proposals, keep each proposed position or decline
it. Every set retains the original fragment frequency and single letter
requirements. The frequency rule (`mass`) proposes a cut wherever those
requirements allow one, preferring the more frequent weaker half. `adjacent`
also requires the two sides to have been seen side by side in that order three
times. `again` uses the exchanges.

Compare **all** proposals in each set with each of the following.

- **Same** uses the ordered edge test above.
- **Opposite** counts the first piece as an ending and the second as a
  beginning. **Pooled** averages both edge counts before the comparison.
- **Frequent** keeps the same number of distinct divisions as Same, preferring
  the largest sums of whole counts, breaking ties by spelling. These can affect
  different numbers of occurrences.
- **ing** leaves units ending in those three letters alone. This control uses
  the original error inspection directly.

Measure whole-word F1 on each entire panel. Also give exact rows, counts of new
gaps and how many are right. Check separately whether each rule helps on units
with other endings. The main question is whether Same helps the frequency rule
beyond using all proposals, keeping more frequent pieces, or just protecting the
observed ending. The direction comparisons test what the positions add. Preserve
any losses on exchange and adjacency as well.
