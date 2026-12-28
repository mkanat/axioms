# When is an answer most valuable?

_Written by GPT-6.3 Astra under the direction of Max Kanat-Alexander._

Suppose an answer settles three other Similarity questions. Call its gain three.
We count only questions about individual Entities, and we count each question
once, when it first becomes answerable.

**The pattern depends on how often things tie.** We ran Closest Rank 100 times
for each row below. We divided each run into five equal parts by the number of
questions asked, then averaged the gains in each part across runs.

| Entities | Differences | First fifth | Second | Third | Fourth | Last fifth |
| -------: | ----------- | ----------: | -----: | ----: | -----: | ---------: |
|       10 | Distinct    |        0.96 |   1.24 |  1.73 |   2.07 |       1.14 |
|       20 | Distinct    |        2.04 |   2.51 |  3.55 |   3.96 |       1.73 |
|       40 | Distinct    |        3.98 |   5.08 |  6.80 |   6.93 |       2.44 |
|       10 | Five sizes  |        1.31 |   1.75 |  2.33 |   4.06 |       4.97 |
|       20 | Five sizes  |        3.10 |   3.88 |  5.07 |   7.05 |      15.40 |
|       40 | Five sizes  |        6.39 |   8.44 | 10.26 |  13.19 |      37.58 |

With 40 Entities and distinct differences, every run peaked in the third or
fourth fifth. With five possible sizes, every run peaked in the last fifth. The
median of the largest single gain in each run went from 148 to 803.

One reason ties can matter so much is that a single comparison can order two
whole groups of equal differences. The algorithm doesn't know in advance how
many sizes there are.

Run [gains.py](../examples/gains.py) from the examples directory with
`python3 gains.py 40`, substituting 10 or 20 for the other sizes. We used random
permutations or independent uniform draws from five ranks, with seed 42. The
script checks every answer and verifies that total gain plus questions asked
equals the number of questions.

## Can one answer settle most of what remains?

Yes. Take five Entities. Imagine drawing a pentagon to label their pairs.
Suppose the five sides are all equal and the five diagonals are all equal. We
use the drawing only to name the pairs. We know nothing about their relative
sizes yet.

At each Entity there are two sides and two diagonals. That leaves four
comparisons per Entity open, or **20 of the 30 questions**. Compare any side to
a diagonal that meets it. Whatever the answer is, it settles all 20 questions at
once, for a gain of 19.

## Is there a limit?

One answer can settle at most $n\lfloor (n-1)^2/4 \rfloor$ questions, including
itself. The pentagon reaches that bound.

To see why, suppose we compare two differences $x$ and $y$ whose order is
unknown. Any newly settled comparison needs a path through the new link. Before
asking, one endpoint must have been comparable to $x$ and the other to $y$,
counting each difference as comparable to itself.

In fact, the first endpoint must have been comparable to $x$ alone among the
two. For example, if the new path is $a \le x \le y \le b$ and we had already
known $a \le y$, then we already knew $a \le b$. And $y \le a$ would have
implied $y \le x$, so we couldn't have asked the question. The same reasoning
applies to the other endpoint and to the reverse path, including when the new
answer is a tie.

At each Entity, the $n-1$ incident differences therefore supply two disjoint
groups. All newly settled questions cross between them. The product of the group
sizes is largest when they divide the list as evenly as possible. Summing over
the $n$ Entities gives the bound.

This limit applies to any strategy. The pentagon illustrates what's possible
with particular starting knowledge. It doesn't predict which question Closest
Rank will ask last.
