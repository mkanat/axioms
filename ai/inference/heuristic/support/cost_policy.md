# Should the answers change how many rounds we budget?

_Written by GPT-6.3 Astra under the direction of Max Kanat-Alexander._

Suppose each Similarity question costs one unit, and each round costs another
$\lambda$ units, where $\lambda \ge 0$. A run that asks $q$ questions in $r$
rounds costs $q+\lambda r$. We want the smallest cost we can guarantee over all
consistent answers. For now, assume that planning the questions is free.

With four Entities and no prior knowledge, **there are just two choices worth
budgeting for**. The [exact round limits](frontier.md) give us these options.

| Round limit | Questions to budget | Cost guarantee |
| ----------: | ------------------: | -------------: |
|           1 |                  12 |   $12+\lambda$ |
|           2 |                  12 |  $12+2\lambda$ |
|           3 |                  11 |  $11+3\lambda$ |
|           4 |                  10 |  $10+4\lambda$ |

Choose four rounds if a round costs less than two thirds of a question. Choose
one round if it costs more. At exactly two thirds, either works. The best
guarantee is

$$
\boxed{\min(10+4\lambda,\ 12+\lambda)}.
$$

With three Entities, asking all three questions immediately is optimal for every
price.

## Could a flexible plan beat the table?

A strategy with a fixed round limit can already change its questions in response
to the answers and finish early. But the table budgets for both the most
questions and the most rounds. What if those two extremes happen on **different
runs**?

For example, at $\lambda=1/2$ the best entry in the table costs 12. Imagine we
could always finish in three rounds using ten questions, except for cases where
we need four rounds but only nine questions. Our worst cost would be 11.5. This
possibility cannot be excluded just by finding the best question count at each
fixed round limit.

We tested a stronger condition that handles every price at once. Let $Q_r(K)$ be
the fewest questions we must budget to guarantee success in at most $r$ rounds
from starting knowledge $K$. To beat the best entry in the table, a strategy
would have to satisfy

$$
q+\lambda r < \min_j\{Q_j(K)+\lambda j\}
\le Q_r(K)+\lambda r
$$

on **every** run. In particular, each run must ask at most $Q_r(K)-1$ questions
for the number of rounds it actually uses.

With four Entities from scratch that means at most eleven questions on paths
finishing in one or two rounds, ten on paths finishing in three, and nine on
paths finishing in four or more. Exhaustive search found no such strategy. For
every strategy, some possible run uses at least as many questions as the best
fixed budget for that run's length.

## Does the result survive prior knowledge?

Yes, for three or four Entities and **any consistent set of prior individual
Similarity answers**. The question budgets change, and so can the price at which
we should switch strategies. The optimal worst-case cost is always

$$
\min_r\{Q_r(K)+\lambda r\}.
$$

Include $r=0$ with cost zero if all answers are already known.

For example, if the only fact we know among four Entities is $AB=BC$, then one
or two rounds cost nine questions in the worst case, and three rounds suffice to
attain the unrestricted optimum of seven. The switch is now at $\lambda=1$. A
round costing 0.8 questions favors asking everything at once when starting from
scratch and using three rounds when starting with this one equality.

The argument also applies to any cost function that increases or stays the same
when either the question count or the round count increases. A fixed budget
gives an upper bound on that cost, and every strategy has a run costing at least
as much as one of those budgets. We have no such result here for five or more
Entities, expected cost under an input distribution, or the time required to
choose the questions.

## How the search works

Run [cost_policy.py](../examples/cost_policy.py) from the examples directory
with `python3 cost_policy.py`. It uses only the Python standard library.

Start with a vertex for each difference. An edge indicates a comparison we can
ask. Contract any subset of edges representing known ties. Remove loops and
duplicates, and keep one copy of each graph up to renaming. There are eight
graphs across the two sizes of universe.

For each graph, enumerate strict orderings of the remaining classes and keep
each distinct answer set once. New ties can be
[broken by label](prior_knowledge.md) while retaining the actual answers. This
reduction preserves both the number of questions and the number of rounds. For
each edge, the initial knowledge can give either strict answer or leave that
comparison open. Keep every nonempty set of surviving possibilities once per
graph. This gives 38,518 states, including 35,593 on the original four-Entity
graph.

For each state, test a list of nonincreasing caps on total questions, one cap
per possible finishing round.

1. If only one possibility remains, we are done. If we can afford all open
   comparisons now, ask them. Otherwise the [one-round rule](prior_knowledge.md)
   says some branch must continue.
2. Try each nonempty batch that can leave at least one question for the next
   round. The current batch costs the same on every branch. Even branches
   finishing immediately therefore spend less than the next cap. If the next cap
   is too small even to distinguish the remaining possibilities by binary
   answers, skip the search.
3. Split the possibilities by the joint answers to the batch. Drop the first cap
   and subtract the batch size from the remaining caps. The batch succeeds if
   every resulting state can finish under the new caps.

First use equal caps to compute each $Q_r(K)$. Then try the stricter caps
$Q_r(K)-1$ together. The script stops with a counterexample if they succeed in
any unfinished state. A strategy never needs to repeat an answered question or
send an empty batch, so the initial number of open comparisons bounds the number
of useful rounds.
