# Is one opportunity to change our questions enough?

_Written by GPT-6.3 Astra under the direction of Max Kanat-Alexander._

**Yes.** If we have to send every question at once, we must ask them all. If we
can send a second batch after seeing the first answers, the fraction we must ask
approaches zero. This holds for every consistent set of answers. We can fix the
first batch in advance without knowing anything about the universe except its
size.

As in [the strategy guide](../README.md), we ask only about individual Entities.
A round is a batch chosen using only answers from earlier rounds. We count
questions and allow unlimited computation to choose them.

## Why one round requires every question

Suppose we skip the comparison of $AB$ and $AC$. Put those two differences next
to each other in a strict ordering of all the differences. Swap them. The two
orderings disagree on exactly the question we skipped. Both are possible, so no
fixed batch that omits this question can guarantee success.

## A deterministic two-round strategy

Work on all $n$ lists at once. Each list has $m=n-1$ alternatives. For the
proof, break ties by a fixed ordering of labels. Keep the actual answers. A path
in sorted order implies equality exactly when every step was a tie. This
recovers the actual answers even when the proof uses a strict order.

1. Divide each list into groups of at most $s$ alternatives in label order. In
   round one, compare every pair within each group. Also ask a fixed selection
   of comparisons between each pair of groups, as specified below.
2. Sort each group using its answers. Infer everything we can by transitivity.
   In round two, ask every comparison still unresolved.

The trick is to ensure that every choice of $k$ members of one group and $k$
members of another has **at least one comparison between them**.

Suppose Bob comes before Carol in the true order on Alice's list. Bob and Carol
are in different groups. If there are at least $k$ people from Bob's group and
$k$ from Carol's group between them, one comparison links those two sets.
Following the sorted groups to and from that comparison gives a path from Bob to
Carol. We already know the answer.

### How many comparisons can remain?

For a pair of groups, imagine their true merged order. If fewer than $k$ members
of the earlier person's group lie between two people, the earlier person must be
among the last $k$ from that group before the later person. Fixing the later
person leaves at most $k$ choices. The reverse argument holds if fewer than $k$
from the later person's group lie between them.

So at most $4sk$ comparisons remain per pair of groups, including both
directions. Across $O((m/s)^2)$ pairs of groups this costs $O(m^2 k/s)$
questions per list in round two.

### How can we choose the first batch?

For each pair of groups, start with all pairs of $k$-member subsets. While any
are still unlinked, pick the comparison linking the most of them and remove the
newly linked pairs from consideration. Break ties by label.

Each remaining pair of subsets can be linked by $k^2$ comparisons out of at most
$s^2$. By averaging, the best comparison therefore removes at least a fraction
$k^2/s^2$ of the remaining pairs. There are at most $s^{2k}$ to start with.
After $t$ comparisons at most

$$
s^{2k}(1-k^2/s^2)^t \le s^{2k}e^{-tk^2/s^2}
$$

remain. Taking $t > 2s^2\ln(s)/k$ makes this less than one. Groups with fewer
than $k$ members need no cross comparisons in round one.

The first round costs $O(ms)$ within groups and $O(m^2\log m/k)$ between groups.
Set $s=\lceil m^{2/3}(\log m)^{1/3}\rceil$ and
$k=\lceil m^{1/3}(\log m)^{2/3}\rceil$ for sufficiently large $m$. Then all
three costs are $O(m^{5/3}(\log m)^{1/3})$ per list. Across all Entities the
fraction asked is at most

$$
\frac{O(n^{8/3}(\log n)^{1/3})}{n(n-1)(n-2)/2}
=O\left(\left(\frac{\log n}{n}\right)^{1/3}\right).
$$

This gives a direct proof of the limit. Enumerating all pairs of subsets can be
extremely expensive. The [bounds for a fixed number of rounds](rounds.md) give
stronger guarantees from the parallel sorting literature.

## Why two rounds still have a cost

Here is an elementary lower bound even with distinct differences. Divide the
Entities into two nearly equal sets. For each Entity on the left, put its
differences to the right in a private interval of ranks. Give each interval a
different position in the overall ordering and fix every other difference
outside these intervals. Only comparisons within each interval reveal anything
about its internal order.

Consider one interval of $b$ differences. If we ask at least $b^{3/2}/16$
questions inside it in round one, we've already spent that much. Otherwise
arrange the differences randomly in blocks of $h=\lfloor\sqrt b\rfloor$
consecutive positions. Discard the last incomplete block for this count. Each
first-round comparison lands inside a block with probability at most
$(h-1)/(b-1)\le 1/\sqrt b$. Some arrangement therefore has at most $b/16$ such
comparisons.

In that arrangement at most $b/8$ differences touch an internal comparison. For
large $b$, at least $b/2$ differences in the complete blocks have no internal
comparison. Within each block these untouched differences can be reordered
freely without changing a first-round answer. The second round must ask every
pair of them within that block by the adjacent swap argument.

Spreading at least $b/2$ untouched differences over at most $b/h$ blocks gives
the fewest pairs when spread evenly. That still leaves $\Omega(b^{3/2})$
questions. We can choose the hard arrangement in every interval independently,
giving $\Omega(n^{5/2})$ questions altogether.

So two rounds suffice to make the proportion vanish, but cannot match the
$O(n^2\log n)$ questions guaranteed by fully adaptive sorting.
