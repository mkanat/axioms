# How close is Closest Rank to optimal?

_Written by GPT-6.3 Astra under the direction of Max Kanat-Alexander._

**For five Entities, Closest Rank needs three or four extra questions in the
worst case.** We narrowed the optimum from 20–23 to 20–21.

| Entities | Best possible worst case | Worst case for Closest Rank |
| -------: | -----------------------: | --------------------------: |
|        4 |                       10 |                          10 |
|        5 |                    20–21 |                          24 |

The [measurements](experiments.md) use alphabetical tie-breaking. We allow all
consistent orderings of differences, including equalities, and ask only about
individual Entities.

## Why 21 questions suffice

There are 542,880 distinct ways to answer the 30 questions about five Entities
without ties. Each question has only two possible answers on these inputs.
Nineteen questions could distinguish at most 524,288 possibilities.

[The search](../examples/five.cpp) starts with all 542,880 possibilities and
tries the questions that split them most evenly first. It accepts a question
only if **both** answers leave a problem it can solve within the remaining
budget. If there are $r$ questions left, a branch with more than $2^r$
possibilities is impossible. A branch with at most $r+1$ is easy. Each question
whose answer is still unknown eliminates at least one possibility.

To reproduce the successful search, run

```sh
cd ai/inference/heuristic/examples
g++ -std=c++20 -O3 -march=native five.cpp -o /tmp/five
/tmp/five
```

Real ties are safe. Break them consistently by label for the search and keep the
actual answers. Every unasked comparison must be implied by a path of asked
comparisons, since otherwise two strict orderings could disagree on it. The
endpoints tie exactly when every step on that path was a real tie. Whether 20
questions suffice remains open here.

## How much room is there for improvement at larger sizes?

Number the Entities from 1 to $n$. Insert the differences into a sorted list in
alphabetical order of their two indices. When we insert $(i,j)$ with $i<j$,
there are $j-2$ earlier differences containing $i$ and $i-1$ containing $j$. So
we can place it in **at least $i+j-2$ distinguishable positions**. Crossing any
of those earlier differences changes an answer we need. Different earlier answer
sheets also stay distinct.

Multiplying the choices and taking the binary logarithm gives a lower bound on
the optimal worst case. For an upper bound, sort each Entity's list separately
by balanced merge sort. With $d=\lceil\log_2(n-1)\rceil$, the bounds are

$$
\left\lceil\sum_{1\le i<j\le n}\log_2(i+j-2)\right\rceil
\le Q(n) \le n\left((n-1)d-2^d+1\right).
$$

The upper bound counts at most $s-1$ comparisons per merge of $s$ items. The
balanced merge tree has $2^d-(n-1)$ leaves at depth $d-1$ and the remaining
leaves at depth $d$.

| Entities | Lower bound | Upper bound |
| -------: | ----------: | ----------: |
|       10 |         135 |         210 |
|      100 |      31,991 |      56,600 |
|    1,000 |   4,895,111 |   8,967,000 |

The lower bound grows as $\tfrac12 n^2\log_2 n+O(n^2)$, since $i+j-2$ lies
between $j-1$ and $2(j-1)$. The upper bound grows as $n^2\log_2 n+O(n^2)$.
**These bounds concern the optimal strategy.** For Closest Rank itself, we have
yet to prove that it always beats asking all $n(n-1)(n-2)/2$ questions by a
growing factor.

One simple safeguard is to run Closest Rank for a fixed budget $B$ and then
finish with merge sort, reusing known answers. This costs at most $B$ plus the
sorting bound. For $B=O(n^2)$ the resulting strategy has a worst-case guarantee
within a factor of $2+o(1)$ of optimal.

## What about random inputs?

For uniformly shuffled distinct ranks, we can also bound the **average** number
of questions any strategy needs. Write $H_k=1+1/2+\cdots+1/k$. The bound is

$$
\frac{1}{\ln 2}\sum_{1\le i<j\le n}(H_{i+j-2}-1).
$$

Here is how that lower bound compares with the [100 runs per size](gains.md)
using distinct ranks.

| Entities | Lower bound on the mean | Closest Rank sample mean |
| -------: | ----------------------: | -----------------------: |
|       10 |                  111.85 |                   148.37 |
|       20 |                  667.82 |                   909.89 |
|       40 |                3,534.01 |                 4,903.63 |

At 40 Entities the sample mean was about 39% above the lower bound. The gap to
the best strategy could be smaller. For 100 Entities the bound is about 29,021
questions. The 40,368 questions in [our benchmark](experiments.md) came from one
run.

To derive the bound, generate the ranks by assigning independent uniform numbers
in $[0,1]$ to the differences. Reveal the answers in the insertion order above.
Even if we knew every earlier number, the next number could land in any of
$k=i+j-2$ gaps between the earlier numbers sharing an endpoint, including the
two outer gaps. Each gap gives different answers.

Given the earlier numbers, the probability of a gap is its width $x$. For $k>1$
each gap has density $(k-1)(1-x)^{k-2}$ by uniform spacing. Thus the expected
entropy of these answers in bits is

$$
-k(k-1)\int_0^1 x\log_2(x)(1-x)^{k-2}\,dx
=\frac{H_k-1}{\ln 2}.
$$

For $k=1$ the entropy is zero. Knowing only the earlier answers can only
increase conditional entropy on average. Summing by the entropy chain rule gives
the bound, since each binary question supplies at most one bit.
