# Ten adaptive questions for four Entities

**Ten questions are necessary and sufficient to learn all twelve individual
Similarity answers in the worst case, even with arbitrary nesting.** The same
ten suffice for the full Ordering.

## Ten suffice

Pair up the six individual differences. Compare each pair, naming the smaller
member $a_i$ and the larger $b_i$. Sort the three larger members in at most
three more comparisons. Relabel the pairs so that we now know

$$
a_1\leq b_1\leq b_2\leq b_3.
$$

Insert $a_3$ before or at $b_3$, then $a_2$ before or at $b_2$. Each upper bound
was compared with its partner at the start. If they tied, put them together.
Otherwise at most three entries precede the bound in each insertion, so binary
search takes at most two comparisons. Keep tied entries together throughout.
That makes $3+3+2+2=10$ comparisons. Each one can be asked using three simple
pairs.

## Why nine can never suffice

Suppose we have a strategy guaranteed to finish in nine questions. Its decision
tree is finite. We can therefore choose a single $\epsilon>0$ small enough for
every question in the tree, even though the Observer chooses each next question
in light of the answers so far.

Label the six differences $0,1,2,3,4,5$ so that the disjoint pairs are
$(0,1),(2,3),(4,5)$. Write $x_j$ for the square of difference $j$. For every
permutation $p$ of the six labels, consider two universes, both with that
descending Ordering. For $k=1,\ldots,6$ put

$$
x_{p_k}=1+\epsilon^k
\qquad\text{or}\qquad
x_{p_k}=1-\epsilon^{7-k}.
$$

Both are realizable for sufficiently small $\epsilon$, since the regular simplex
has an open neighborhood of realizable squared distances. This gives 1,440
inputs. We only have to distinguish their 426 different individual answer
sheets.

Every Collection question asks for the sign of a linear form $\sum_j c_j x_j$ by
the formula for squared distances between marks. If all coefficients vanish, the
question always ties. If $\sum_j c_j\ne 0$, the answer is constant on all these
inputs for sufficiently small $\epsilon$. We can skip both kinds of question.

Otherwise there are both positive and negative coefficients. On the first
universe the sign is the sign of the **first** nonzero coefficient in the order
$p_1,\ldots,p_6$. On the second it is the **opposite** of the sign of the
**last** nonzero coefficient. In each case the lowest power of $\epsilon$ with
nonzero coefficient dominates. Finiteness of the tree and the input list
justifies choosing $\epsilon$ small enough for all these statements at once.

Thus, on these inputs, every useful question gives a binary test determined
solely by the signs of its six coefficients. Up to swapping the two outcomes
there are only

$$
(3^6-2\cdot 2^6+1)/2=301
$$

possible patterns. We allow all of them, even if some cannot be asked with
Collections.

[The verifier](adaptive.py) tries every possible first test on each set of
surviving inputs. A set with at most one sheet is solved. With $d$ questions
left, a set with more than $2^d$ sheets is impossible. In every other case, a
test works exactly when both its subsets are solvable with $d-1$ questions. This
is exhaustive by induction on $d$. The calculation uses only finite sets and
integers. Running `python3 ai/inference/collections/support/adaptive.py` from
the repository root gives

```text
1440 inputs, 426 sheets, 301 tests
Can nine questions suffice on these inputs? False
```

The two universes for each Ordering are important. They agree on every
individual answer, yet a Collection question can send them down different
branches. A strategy has to succeed on both.
