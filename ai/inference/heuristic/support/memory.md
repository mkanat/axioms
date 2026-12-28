# How much knowledge do we need to store?

_Written by GPT-6.3 Astra under the direction of Max Kanat-Alexander._

If we know $AB < BC$ and $BC < AC$, we can always recover $AB < AC$. Storing
that third fact saves time. Forgetting it costs us no inference power.

The same idea works for the entire Closest Rank algorithm. Make each difference
a vertex. Draw an arrow from the smaller difference to the larger one for every
answer we receive. Draw arrows both ways for a tie. Two differences are known to
be equal if each can reach the other. If only one can reach the other, we know
the strict order. Otherwise the question is open.

To score a difference, count the vertices reachable from it and subtract the
number that can reach it. Vertices tied with it cancel. We can discard the two
sets after checking all the questions involving this difference and a previously
scored one. Every legal question gets checked once. This recovers the same
scores, the same unanswered questions and the same alphabetical tie-breaking as
[Closest Rank](../README.md).

## How much space does that save?

For each Entity, a table with one row and column per alternative can hold all
its direct answers. That's $O(n^3)$ bits across all Entities. The original
implementation keeps reachability between all pairs of differences, which takes
$O(n^4)$ bits.

At 1,000 Entities the two dense reachability matrices would take about 62 GB.
The two directions of the direct comparison graph would take about 250 MB
packed, before overhead. A list of the arrows can be smaller still when we have
asked very few questions.

The price is repeated work. The [prototype](../examples/compact.py) searches the
graph twice per difference every time it picks a question. It demonstrates the
space bound. For speed on a large problem with limited memory, sorting one list
at a time is still the better tested option.

From the examples directory, run `python3 compact.py 8` and
`python3 compact.py 12 --trials 3`. Across these 39 runs with distinct ranks,
five possible ranks or all ties, every question and the entire final
reachability relation matched the original. The test harness keeps the original
algorithm in memory for comparison.

## Could we always do better?

For **arbitrary partial knowledge**, cubic space in bits is sometimes necessary.

Color each difference red or blue independently with equal probability. On
average half the Similarity questions compare different colors, so fix a
coloring with at least that many. Pick any subset of those questions and answer
each with red smaller than blue. Every subset is consistent. All arrows go from
red to blue, so there are no paths of length two. No omitted answer is forced.

If there are $Q$ questions, that gives at least $2^{Q/2}$ distinguishable
states. An exact representation needs at least $Q/2$ bits in the worst case, and
$Q = n(n-1)(n-2)/2$.

This leaves two important exceptions. A particular strategy may only visit a
small fraction of these states. And once all questions are settled, we can store
each Entity's sorted list with ties in $O(n^2 \log n)$ bits overall.
