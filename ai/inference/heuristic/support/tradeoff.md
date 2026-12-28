# What does it cost to ask questions in fewer rounds?

_Written by GPT-6.3 Astra under the direction of Max Kanat-Alexander._

With four Entities and no prior knowledge, the best strategy can settle all
twelve Similarity questions by asking at most ten. How many times do we have to
wait for answers?

| Rounds available | Questions needed in the worst case | Extra questions |
| ---------------: | ---------------------------------: | --------------: |
|                1 |                                 12 |               2 |
|                2 |                                 12 |               2 |
|                3 |                                 11 |               1 |
|                4 |                                 10 |               0 |
|        5 or more |                                 10 |               0 |

[The exact search](frontier.md) shows that reducing ten sequential rounds to
four is free. Cutting from four to three costs a question. Cutting from two to
one is free again. There is no fixed price per round.

A round means choosing a batch of questions before seeing any of its answers.
Throughout this note we minimize the worst-case number of questions. We assume
consistent answers and no limit on how many questions we can send at once.

## An example where we can calculate the whole tradeoff

Suppose all we have left to do is place one difference in a sorted list of $k$
distinct differences. We can compare it to any member of the list. It might also
tie with a member.

This situation can arise with ordinary Similarity questions. With five Entities,
suppose we know

$$
AC < AD < AE < BE < BD < BC.
$$

Every consecutive pair shares an Entity. Suppose we also know $AC < AB$ and that
all legal comparisons except the five between $AB$ and the rest of this list are
settled. For instance, take $CD$, $CE$ and $DE$ in that order above the entire
list. None shares an Entity with $AB$.

There are six places $AB$ could go without a tie. **One round costs five
questions. Two rounds cost only three.** Ask how $AB$ compares to $BE$ first. If
it's smaller, compare it to $AD$ and $AE$ together. If it's larger, compare it
to $BD$ and $BC$ together. A tie with $BE$ finishes the job immediately. Even
with unlimited rounds, two binary answers could only distinguish four places.

### The exact formula

Let $I_r(k)$ be the smallest number of questions needed to insert one difference
into a list of length $k$ with at most $r$ rounds. Then

$$
\boxed{
I_r(k)=\min\left\{\sum_{i=1}^r b_i :
\prod_{i=1}^r (b_i+1)\ge k+1\right\}
}
$$

where the $b_i$ are nonnegative integers. They tell us how many questions to
budget for each round.

**Why this is necessary.** Consider just the $k+1$ positions without ties.
Comparing against $b$ list members in a round splits those positions into at
most $b+1$ intervals. An answer can always leave us in a largest interval.
Repeat that argument in each round, even if the algorithm adjusts each batch
size after seeing earlier answers. On this path at least $(k+1)/\prod_i(b_i+1)$
positions survive. We need just one left.

**Why this suffices.** In each round choose the $b_i$ comparisons that split the
remaining positions as evenly as possible, or compare against every remaining
member if fewer are available. A tie settles the insertion. Otherwise the
largest remaining interval shrinks to at most its previous size divided by
$b_i+1$, rounded up. Repeated ceiling division by integers gives the same result
as dividing by their product and rounding up once. When one position remains,
all possible ties have been ruled out as well.

**How to compute it.** For a given total budget $t$, spread the questions as
evenly as possible across the $r$ rounds. This maximizes the product, since
moving one question from a larger batch to a smaller one increases the product
whenever their sizes differ by at least two. If $t=ar+s$ with $0\le s<r$, the
most positions we can distinguish are

$$
(a+1)^{r-s}(a+2)^s.
$$

Find the first budget where this reaches $k+1$.

| Open comparisons | 1 round | 2 rounds | 3 rounds | 4 rounds | 5 rounds |
| ---------------: | ------: | -------: | -------: | -------: | -------: |
|                3 |       3 |        2 |        2 |        2 |        2 |
|                5 |       5 |        3 |        3 |        3 |        3 |
|                7 |       7 |        4 |        3 |        3 |        3 |
|               15 |      15 |        6 |        5 |        4 |        4 |
|               31 |      31 |       10 |        7 |        6 |        5 |

The five-Entity example generalizes. With $p=n-2$ other Entities, use

$$
AC_1 < \cdots < AC_p < BC_p < \cdots < BC_1.
$$

Place all differences between the $C_i$ above this chain in a fixed order and
supply all legal answers except those comparing $AB$ with the final $k$ chain
members. When $k<2p$, specify that $AB$ exceeds the initial $2p-k$ members. All
$k+1$ strict positions are possible, so the formula applies for every
$k\le 2(n-2)$.

## A guarantee for any starting knowledge

Let $D$ be the minimum worst-case number of questions with unlimited rounds,
starting from knowledge $K$. Suppose we have only $r$ rounds. We can play out
the next few steps of an optimal strategy in advance, asking all the questions
we might need on either branch.

For example, to cover two sequential steps in one round, ask the first question
and both possible follow-up questions. We can restrict the planning to strict
answers because we can [break new ties consistently](prior_knowledge.md) and
reconstruct the actual answers afterward.

A block of $h$ steps in a binary decision tree has at most $2^h-1$ questions.
Split the $D$ steps into $r$ blocks as evenly as possible. If $D=ar+s$ with
$0\le s<r$, then

$$
D \le Q_r(K) \le
\min\left\{|E(K)|,\ (r-s)(2^a-1)+s(2^{a+1}-1)\right\}.
$$

Here $Q_r(K)$ is the optimal worst-case cost in at most $r$ rounds and $|E(K)|$
is the [one-round cost](prior_knowledge.md). We can skip duplicates within a
batch and reuse answers from earlier rounds. Planning this way requires access
to a decision tree and can be expensive.

The bound can be exact. Take $k=2^D-1$ in the insertion example and suppose $r$
divides $D$. The unlimited-round optimum is $D$ by binary search. By the
arithmetic-geometric mean inequality,

$$
2^D \le \prod_i(b_i+1)
\le \left(1+\frac{\sum_i b_i}{r}\right)^r.
$$

So every strategy needs at least $r(2^{D/r}-1)$ questions, exactly the budget
above. For example, reducing eight rounds to two can raise the cost from eight
to thirty questions when 255 comparisons remain open.

## What changes when we start from scratch?

The insertion example has unusually specific prior knowledge. From scratch,
[the general bounds](rounds.md) give a different comparison. For any fixed
number of rounds $r\ge 2$, the worst-case cost grows faster than the
unrestricted $\Theta(n^2\log n)$, but slower than the $\Theta(n^3)$ questions
needed in one round. Even [two rounds](two_rounds.md) suffice to make the
fraction explicitly asked approach zero. To bring the cost down to
$O(n^2\log n)$, [the round bound](frontier.md) shows that $\Theta(\log n)$
rounds are necessary and sufficient. This establishes the growth rate. It leaves
the minimum rounds for the exact optimum open in general.

This leaves room for different practical choices. If we pay per question, even a
small increase may matter. If we pay primarily for waiting, we may want to send
more questions at once. And the time spent **choosing** the batch matters, too.
In the [Closest Rank experiments](batch_closest.md), increasing the batch limit
from 1,024 to 5,000 reduced 44 rounds to 14 on the same 100 Entities. It also
raised the question count from 41,376 to 42,850 and the CPU time from 8.98 to
18.26 seconds. Those are measurements of a particular strategy. The bounds above
concern what any strategy can guarantee.
