# When should we switch strategies?

_Written by GPT-6.3 Astra under the direction of Max Kanat-Alexander._

Suppose we're finishing two lists. Each needs just one difference inserted into
a sorted group of three. We can finish either list by asking three questions
now, or by asking about the middle member and then at most one other member in a
second round.

If a round costs as much as 1.5 questions, we'd finish either list immediately
on its own. Three questions and one round cost 4.5. Two questions and two rounds
cost 5. But **when we can ask about both lists together, we should switch to two
rounds**. We pay for the wait only once.

| Plan for both lists                 | Worst-case questions | Rounds | Worst-case cost |
| ----------------------------------- | -------------------: | -----: | --------------: |
| Ask everything                      |                    6 |      1 |             7.5 |
| Ask about both middle members first |                    4 |      2 |               7 |

This can happen with five Entities. Suppose we know $AC<AD<AE$ and $BE<BD<CD$.
Place $AB$ in the first list and $BC$ in the second. Suppose every legal
comparison between the two groups puts the first group earlier, and all
remaining comparisons involving $CE$ and $DE$ are settled with both differences
above the groups. Either insertion can come out any way regardless of the other.

We use the [paper's ordering assumptions](../README.md), with unlimited batch
size and cost $Q+\lambda R$ for $Q$ questions and $R$ rounds, $\lambda\ge 0$. We
exclude planning time.

## How to recognize independent work

1. Combine differences known to be equal. Draw an arrow from the smaller group
   to the larger for each known strict comparison.
2. For every [open pair we can ask about](prior_knowledge.md), draw arrows
   **both ways**. These arrows represent possible future answers.
3. Split the graph into strongly connected components. Two groups belong
   together if each can reach the other by following arrows.

Every open question belongs to one component. A path between its endpoints can
never leave that component and return. Moreover, we can combine any consistent
answers within the components by putting the components in topological order,
respecting every arrow between them.

This gives an exact rule for any fixed round limit $r$. If $Q_r(C)$ is the
minimum worst-case question budget for component $C$ in at most $r$ rounds, then
the budget for the whole state $K$ is

$$
Q_r(K)=\sum_C Q_r(C).
$$

Running the component strategies in parallel attains this budget. For the
reverse direction, consider the batch sent to each component in the first round.
Within each component some answer leaves a worst-case budget for $r-1$ rounds at
least as large as its original budget minus the questions just asked. Otherwise
we'd have improved the original budget. We can choose all these answers
simultaneously and repeat the argument each round.

Use any known generating set of comparisons in step 1. The component search
takes linear time in the graph size, though listing the open pairs can itself be
expensive. As we learn answers the components can split further.

## A safe switch on any input

The [final batch test](last_round.md) checks whether a proposed batch of $b$
independent questions always leaves work for another round. We can strengthen it
by counting **how many components still need work**.

Temporarily give every proposed question a tie. Count the components of the
original graph that still contain an open question under these hypothetical
answers. Call this count $h$. A tie includes every arrow either strict answer
could add, so each of those components will still need at least one question
whatever the real answers are.

If $p$ questions finish everything now, switch to that plan whenever

$$
h>0 \quad\text{and}\quad p\le b+h+\lambda.
$$

Continuing costs at least $b+h+2\lambda$. Finishing costs $p+\lambda$. This
switch costs no more on **every input** than sending the proposed batch.

For example, suppose four independent components each have one open question,
and the proposed batch asks just one. At $\lambda=1$, the earlier test only
certifies a switch for $p\le 3$. Counting all three remaining components
certifies it for $p=4$. Finishing costs 5 and continuing costs at least 6.

## An optimal switch for independent insertions

Suppose each unfinished component consists of one difference to insert among
$k_i$ strictly ordered groups, with all $k_i$ comparisons open and legal. Here
we can minimize the **worst-case cost** even against strategies that change
their plans after seeing answers.

1. For each possible round limit $r$ from 1 through
   $\max_i\lceil\log_2(k_i+1)\rceil$, calculate $\lambda r+\sum_i I_r(k_i)$. The
   [insertion formula](tradeoff.md) gives $I_r(k)$, the fewest questions needed
   in the worst case. Beyond this range binary search already attains the
   minimum question count.
2. Pick the cheapest limit. For each insertion spread its question budget as
   evenly as possible over those rounds.
3. In each round use the allotted comparisons to divide each surviving list into
   intervals as evenly as possible. Ask about all remaining members if the
   allowance covers them. Send the questions for all lists together. A tie
   finishes that insertion. Otherwise keep only the interval containing the new
   difference.

Why can't a flexible plan do better? In every insertion, in every round, choose
strict answers leaving the largest possible interval. Asking $b$ questions
divides the possible positions into at most $b+1$ intervals. If the algorithm
finishes in $r$ rounds on this run, the product of those factors for insertion
$i$ must be at least $k_i+1$. The insertion formula therefore forces at least
$I_r(k_i)$ questions for **each** insertion on the same run. This proves the
minimum in step 1 is exact.

### A shortcut for deciding whether to finish now

Calculate the savings from allowing two rounds,

$$
S=\sum_i \big(k_i-I_2(k_i)\big),\qquad
I_2(k)=\left\lceil 2\sqrt{k+1}\right\rceil-2.
$$

The two-round formula follows by splitting the budget as evenly as possible to
maximize the product of the two factors. **Finishing now is optimal exactly when
$\lambda\ge S$.**

If $\lambda<S$, two rounds win. For the converse, asking about the middle member
and then every remaining candidate gives $I_2(k)\le 1+\lfloor k/2\rfloor$. For
$k\ge 2$ even unlimited rounds need at least two questions in the worst case, so
$k-I_r(k)\le 2(k-I_2(k))$. For $k=1$ both savings are zero. Thus three or more
rounds can save at most $2S$ questions while costing at least $2\lambda$ extra.
In the opening example the threshold is 2.

This exact price test depends on the insertion structure. For general components
the fixed-round budgets still add, but the worst cases for different round
limits needn't occur on the same run. The
[general cost question](cost_policy.md) requires a separate argument.
