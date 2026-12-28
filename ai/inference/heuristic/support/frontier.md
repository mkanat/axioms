# How many rounds does an optimal strategy need?

_Written by GPT-6.3 Astra under the direction of Max Kanat-Alexander._

With four Entities, ten questions always suffice if we can choose them one at a
time. **We can still do it in four rounds. Three rounds require eleven
questions, and two rounds save nothing at all.**

A round is a batch of questions chosen before we see any of their answers. Let
$Q_r(n)$ be the smallest worst-case question count achievable with at most $r$
rounds, starting from scratch. Write $Q_\infty(n)$ for the same quantity without
a round limit.

| Entities | 1 round | 2 rounds | 3 rounds | 4 rounds | Unlimited | First round limit attaining the optimum |
| -------: | ------: | -------: | -------: | -------: | --------: | --------------------------------------: |
|        3 |       3 |        3 |        3 |        3 |         3 |                                       1 |
|        4 |      12 |       12 |       11 |       10 |        10 |                                       4 |

For example, one optimal four-round strategy starts by asking whether $AB$ is
smaller than, equal to or larger than $AC$, and the same question about $AD$ and
$BD$. Whatever the answers, we can finish in three more rounds using at most
eight more questions in total.

## How to check the table

Start with strict orderings of the differences. There are six differences
between four Entities, giving $6!=720$ orderings. Two orderings can agree on all
twelve questions, since we only compare differences sharing an Entity. Discard
duplicate answer sets and 426 possibilities remain.

At any point we know which possibilities agree with all the answers so far. To
test a budget of $b$ questions with $r$ rounds left, use the following
procedure.

1. If more than $2^b$ possibilities remain, the budget cannot suffice. On strict
   inputs each answer supplies at most one bit.
2. If we can afford every question that still has two possible answers, ask them
   together. If we can't, and only one round remains, the
   [one-round result](prior_knowledge.md) proves that we must fail.
3. Otherwise try each possible first batch of open questions. Split the
   possibilities by the joint answers to the batch. For a batch of size $s$,
   each resulting group must be solvable with $b-s$ questions and $r-1$ rounds.
   A single batch meeting that condition suffices.

It is safe to skip batches larger than $\max(1,b-r+1)$. Once we have asked that
many questions, there are enough rounds to ask every remaining budgeted question
separately. A larger first batch can therefore be split without increasing its
cost.

First find the smallest feasible $b$ using $b$ rounds. This gives the
unrestricted optimum because any strategy asking at most $b$ questions can be
completed within $b$ rounds. Then increase the round limit from one until we
reach the same budget. For four Entities, the two-round result also has a direct
interpretation. For every one of the $2^{12}$ possible first batches, some
consistent answers leave **every omitted question open**.

Ties do not increase the required budget. Follow the strict strategy by breaking
ties in a fixed order of difference labels, keeping the actual answers. Each
required comparison follows from a directed path of queried comparisons, since
otherwise two strict extensions could disagree about it. Its endpoints are equal
exactly when every step was a real tie.

Run [frontier.py](../examples/frontier.py) from the examples directory with
`python3 frontier.py`. The program prints the budgets and the indices of one
feasible first batch in the [shared question order](../examples/similarity.py).
It also replays the selected strategies on all 13 and 3,147 answer sets
respectively, including ties, and checks each inferred answer.

## Can a fixed number of rounds keep the optimal question count?

No. In fact, **any strategy that guarantees $O(n^2\log n)$ questions needs at
least $\Omega(\log n)$ rounds**. This applies even if we allow a constant factor
more questions than the optimum.

Let $m=\binom{n}{2}$ and let $S$ be the number of strict answer sets. Consider a
batch of $q$ questions. Draw a graph on the $m$ differences, with one edge per
question. Direct each edge from the smaller difference to the larger. No
directed cycle is possible.

The number of arrows pointing into each vertex determines the entire
orientation. Indeed, if two orientations gave the same counts, keep only the
edges on which they disagree. At each vertex exactly as many of these arrows
enter as leave. Starting anywhere with an arrow and following the arrows would
eventually produce a directed cycle.

At a vertex with $d_i$ incident questions the incoming count can range from zero
to $d_i$. Since $\sum_i d_i=2q$, the arithmetic–geometric mean inequality bounds
the number of possible batch outcomes by

$$
\prod_{i=1}^m(1+d_i) \le \left(1+\frac{2q}{m}\right)^m.
$$

After each round, follow the outcome that leaves the most possible answer sets.
Its share is at least the reciprocal of the number of outcomes. By the end only
one answer set can remain. If the batch sizes on this path are $q_1,\ldots,q_r$
(padding with zeros) and the total budget is $Q$, another application of the
same inequality gives

$$
S \le \prod_{j=1}^r\left(1+\frac{2q_j}{m}\right)^m
  \le \left(1+\frac{2Q}{mr}\right)^{mr}.
$$

Thus $Q_r(n) \ge \tfrac{mr}{2}(S^{1/(mr)}-1)$. The
[counting argument](bounds.md) gives $\log_2 S=\Omega(m\log n)$. If
$Q=O(m\log n)$, taking logarithms and dividing by $m\log_2 n$ shows that
$x=r/\log_2 n$ must satisfy

$$
x\log_2(1+C/x) \ge c
$$

for some positive constants $C,c$. The left side approaches zero as $x$
approaches zero. Hence $r$ must be at least a constant times $\log n$.

## Are logarithmically many rounds enough?

Yes, to achieve the optimal growth rate. Ajtai, Komlós and Szemerédi's
[Sorting in c log n parallel steps](https://doi.org/10.1007/BF02579338) gives a
sorting network that orders a list in $O(\log n)$ layers, each using disjoint
pairs of positions. Run one such network per Entity, processing the same layer
on all lists at once. Each comparison is a legal Similarity question. The
positions to compare are fixed, but the Entities occupying them depend on
earlier answers.

One final batch comparing neighbors on each sorted list identifies every tie. In
total we use $O(n^2\log n)$ questions in $O(\log n)$ rounds. Together with the
lower bound, this gives **$\Theta(\log n)$ rounds to achieve the optimal growth
rate**.

This leaves open how many rounds suffice to attain the **exact** optimum for
general $n$. The [fixed-round bounds](rounds.md) address the complementary
question of how many questions a given round budget requires.
