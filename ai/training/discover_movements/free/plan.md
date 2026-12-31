# Can we use a movement at an unmarked position?

We saw some new insertions succeed on deliberately paired English. We also saw
that telling the writer to insert at a random position was very misleading. Now
try recognizing such positions with just the words already visible.

We tried this on the first 1,218 PG-19 training books (100,039,482 token
positions). We used those observations, including the breakdown by agreement, to
design this test. We have not run this procedure on the remaining books. Other
studies have used the books and made the indexes. Treat these as new
measurements within a shared research corpus.

## Recognize the new order

In each observation of the discovered A B C D → A C x B D movement, use the last
word a of A. This was the most informative origin under the criterion in the
[original plan](../plan.md). Require a to occur in at least two such movements
with exactly one distinct x across them. Retain B and C separately from all the
observations of this movement. Keep a, B and C only if every token in the
respective Collection begins with a letter. Require at least two words in C to
make an accidental coincidence less likely. There is no such restriction on x.

On every token position including paragraph ends in the remaining books, look
back for a C. Keep the longest match at each cut. Exclude a cut if that entire a
C was seen in any position within an utterance in Tatoeba training or a
paragraph in the first books. For the **primary** comparison require the chosen
x from a to have occurred at least once with that C in an insertion movement,
under a different a. This is the shared subset.

Also show all new openings before requiring agreement. In separate breakdowns,
ask what happens when C had only that x, had never had x, had another preferred
insertion by count, or when a predicts one of the two leading insertions in the
[earlier challenge](../challenge.md). Separately require a B C observed in any
position in either of the earlier sources, with B observed in that role in the
movement. Test this latter condition alone and with the shared condition.

## Check the actual continuation

Our main comparison is the insertion x from a against the existing
[nearest](../../completion/positions.py) procedure using the first books, given
precisely the same a C and no further words. Score exact next Mass, including
paragraph ends. Report coverage, total successes, the mean success rate across
distinct a C, and the number of books with more, equal or fewer successes. A
book needs at least one eligible cut to count.

Also try the most common insertion overall among the retained C, the most common
insertion given C, and nearest from Tatoeba. In each prior source try the most
frequent next Mass after C, the most frequent at distance |C| + 1 from a and the
greatest product of these two counts for the same candidate, using the first of
these when no Mass occurs at both positions. Ties in counts use alphabetical
order. Nearest has its own tie rules.

Where a B C has been observed, offer the leading x followed by the most frequent
such B across both earlier sources. Compare with extending each nearest answer
repeatedly to that same length with its own choices. Allow paragraph end in the
final position. This longer task checks the whole continuation, including x. It
has no requirement for any particular relation between this B and the new
opening in the book. Predicting the exact B may be especially difficult.

Counts are descriptive. A phrase can recur across books or appear in related
editions. The comparisons use the same positions and new strings. They do not
establish that writing in one book was independent of writing in another.
