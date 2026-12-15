# The Cost of a Question

[Read the paper](the_cost_of_a_question.md) · [PDF](the_cost_of_a_question.pdf)
· [TeX](the_cost_of_a_question.tex) · [Lean proofs](lean/README.md)

How many Similarity questions does it take to solve a problem? Which can we ask
together, and which have to wait for earlier answers?

This is **query complexity**. We count the questions a strategy asks. We leave
the cost of following the strategy itself out of that count. The input stays
fixed. Even when we allow creation, we never change an existing Entity.

Imagine finding the smallest number in an unsorted list using only comparisons.
The Observer faces the same problem on a line. Eight points lie to the right of
O. Which one is nearest? To compare two points, ask which one O is more similar
to.

| Algorithm                  |   Total work | Questions in each round |    Depth |
| -------------------------- | -----------: | ----------------------- | -------: |
| Linear scan                |  7 questions | 1, 1, 1, 1, 1, 1, 1     | 7 rounds |
| Parallel tournament        |  7 questions | 4, 2, 1                 | 3 rounds |
| Compare every pair at once | 28 questions | 28                      |  1 round |

## How much work is necessary?

If we ask one question at a time, seven are enough and no strategy can guarantee
the answer in fewer. That's the minimum **work** for these eight points using
the paper's two elementary Similarity questions and no new Entities.

## How much can we do in parallel?

In a linear scan, each winner faces the next point. In a tournament, we can
compare four pairs in parallel, then two pairs of winners, then the finalists.
That's the same **work** in less than half the **depth**.

What makes those first four comparisons parallel? We can choose all four without
knowing any of their answers. That's what we mean by a round. We can count
rounds without assuming anything about processors or clocks.

To finish in one round, we have to choose every question up front. Under the
same rules, the paper proves that **28 questions are necessary**. It also proves
how the minimum work grows with the number of points for any fixed number of
rounds.

## How much work does each thread do?

Follow the eventual winner through the tournament. Its three comparisons form a
chain. Each one after the first needs the preceding result.

We can also assign the questions to threads. Suppose four threads can each ask
one question per round and share their results between rounds. All four start,
two handle the semifinals, and one of those handles the final. Their totals are
**3, 2, 1, 1**. Give the final to a thread that sat out the semifinals and the
totals become **2, 2, 2, 1**.

The work, the rounds and the chain of comparisons are the same either way. The
work per thread depends on how we assign the questions.

## What if the Observer can create new Entities?

We count **creation** separately. Sometimes no amount of work on the existing
points can replace one new Entity.

![Two arrangements in which every elementary question has the same answer but a nested Collection question distinguishes the two.](figures/quarter.svg)

Every elementary question about A, B and C gives the same answer in both
drawings. But is the distance from A to B less than a quarter of the distance
from A to C? The answer is yes in the top drawing and no in the bottom one.
Create Y at the midpoint of A and C, the right-hand open circle. Now one
elementary question settles it. Is B closer to A than the midpoint of A and Y
is?

The paper counts the decisions inside such Collection constructions and works
out the cost of rereading [a computer on a line](../../computer/) after every
step.
