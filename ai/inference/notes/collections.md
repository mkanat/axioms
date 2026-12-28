# Collections and Orderings

Research notes for
[Part III of Inference from Similarity](../../inference.md#part-iii-collections-and-orderings).

**Two Collection answers can force all twelve individual Similarity answers
among four Entities.** They can even force the exact relative positions of the
four Entities. The five-decision lower bound in [Part II](notes.md) still
applies when each question compares two individual differences. The new
ingredient is a Collection question that can force a point to coincide with a
Collection's mark.

## What are we trying to learn?

Take $n\geq 3$ distinct individual Entities in arbitrary finite Euclidean
dimension. Write $m=\binom n2$ for the number of individual differences.
Reversing the alternatives gives the same question. Ties count as answers.

- An **individual Similarity answer sheet** compares every pair of differences
  sharing an Entity. It has $n\binom{n-1}{2}=m(n-2)$ entries.
- A **full Ordering** ranks all $m$ differences, allowing ties. It settles
  $\binom m2$ comparisons, including $3\binom n4$ comparisons of disjoint pairs.
  Each set of four Entities has three ways to split into two pairs.
- **The complete set of Collection answers** determines the whole shape up to
  Euclidean similarity, by
  [Section 37.1 of Space From Reason Alone](../../../space/space_from_reason_alone.md#371-the-euclidean-representation-theorem).
  This is a stronger target than a full Ordering.

For a given universe, a **description** is a set of true answers that forces the
target in every universe consistent with them. The shortest description can
depend on the universe. An **adaptive guarantee** counts the questions needed in
the worst case when we choose each question after seeing earlier answers. We
count answers, regardless of the size of a finite Collection expression. Every
question must satisfy Participation.

| Target                | Questions allowed                            | Shortest description over all universes | Largest minimum description | Adaptive guarantee, order of growth |
| --------------------- | -------------------------------------------- | --------------------------------------: | --------------------------: | ----------------------------------: |
| Individual Similarity | Individual Similarity only                   |                                   $m-1$ |                    $n(n-2)$ |                 $\Theta(n^2\log n)$ |
| Individual Similarity | Arbitrary Collections                        |                                   $n-2$ |                       $m-1$ |                 $\Theta(n^2\log n)$ |
| Full Ordering         | Direct comparisons of individual differences |                                   $m-1$ |                       $m-1$ |                 $\Theta(n^2\log n)$ |
| Full Ordering         | Arbitrary Collections                        |                                   $n-2$ |                       $m-1$ |                 $\Theta(n^2\log n)$ |

The first row summarizes Part II for $n\geq4$. For three Entities the largest
minimum individual description is two. The Collection rows allow nesting. They
hold even if all three participants must be Collections.

If the questions must all be
[chosen in advance](../collections/support/fixed.md), we need every target
comparison even with arbitrary nesting. On four Entities this means twelve
questions for individual answers or fifteen for the Ordering.

Two further results distinguish the answers from the particular drawing that
gave them. The [line criterion](../collections/support/lines.md) characterizes
which answer sheets and Orderings can ever attain $n-2$. The
[shape theorem](../collections/support/shape.md) gives the exact cost of
specifying every Collection answer when the squared distances are rational up to
scale.

The [first $k$ decisions](../collections/support/first.md) can settle at most as
many individual answers or Ordering comparisons as there are among $k+2$
Entities. Both bounds are attainable. With
[simple pairs](../collections/support/first_two.md) the first two decisions
instead settle at most nine individual answers or eleven Ordering comparisons.
There is also a
[complete count for four Entities](../collections/support/four_costs.md) by
minimum description length, when we may choose any drawing with the target
answers.

### How much existing knowledge saves on four Entities

Each starting fact answers a different individual Similarity question. We can
choose the remaining answers, with arbitrary nesting. These counts are
**additional** decisions. They include every consistent start, even where the
starting facts are redundant.

| Starting answers                               | Possible starts | One more forces individual answers | One more forces the Ordering | One more forces the [shape](../collections/support/shape_priors.md) |
| ---------------------------------------------- | --------------: | ---------------------------------: | ---------------------------: | ------------------------------------------------------------------: |
| None                                           |               1 |                                  0 |                            0 |                                                                   0 |
| One                                            |              36 |                                  0 |                            0 |                                                                   0 |
| [Two](../collections/support/two_known.md)     |             594 |                                534 |                          522 |                                                                  60 |
| [Three](../collections/support/three_known.md) |           5,828 |                              5,780 |                        5,756 |                                                               1,360 |

All other starts in the table require exactly two more decisions. In particular,
after two or three known answers **any tie** lets us finish the individual
answers or the Ordering with one more. For the shape, we need two ties with
different pairs of alternatives. The one exception up to relabeling is a start
giving $AB=AC=BD=CD$, which needs two more. With one known answer even a tie
saves nothing. See the
[connection argument](../collections/README.md#are-we-still-just-connecting-the-differences)
and the [component bound](../collections/support/components.md) for general
results.

For a
[single known simple Collection answer](../collections/support/one_known.md) the
result is different. On four Entities 36 of 585 possible starts let us finish
the individual answers with one more nested answer. None let us finish the
Ordering or shape with one more. For larger universes there is also a
[test for a whole list](../collections/support/credit.md) of simple answers.

## What a single Collection comparison adds

For four Entities, consider these three Orderings.

$$
\begin{aligned}
AC &< BD < AB = BC = AD = CD,\\
AC &= BD < AB = BC = AD = CD,\\
BD &< AC < AB = BC = AD = CD.
\end{aligned}
$$

They agree on all twelve individual answers. Ask $(A,B)$ to compare $(B,C)$ and
$(A,D)$. The two distances between marks are $AC/2$ and $BD/2$. So this one
question distinguishes the three Orderings. Participation permits us to select
A, C and D respectively.

The same construction compares any two disjoint pairs. For a shared endpoint,
ask $(A,C)$ to compare $(B,C)$ and $(A,B)$. The two distances are $AB/2$ and
$BC/2$. We can select A, C and B respectively. Thus even a strategy using both
individual and Collection questions can be run using only Collection questions
at the same cost.

Here is what happens if the comparison of $AC$ and $BD$ is the **only** answer
supplied.

| Known     | Individual answer sheets | Full Orderings |
| --------- | -----------------------: | -------------: |
| Nothing   |                    3,147 |          4,683 |
| $AC < BD$ |                    1,591 |          2,071 |
| $AC = BD$ |                      389 |            541 |
| $BD < AC$ |                    1,591 |          2,071 |

All three answers to each individual question remain possible in each row. The
rows overlap in the answer-sheet column because a single sheet may admit several
Orderings. We can learn a constraint on later answers without settling a single
individual question. For instance, once $AC=BD$, learning $AB<AC$ also settles
$AB<BD$.

## One answer can put an Entity exactly halfway between two others

Let $X=(A,C)$. Ask B about X and $(B,X)$ and supply the answer

$$
X \mathrel{-} B \mathrel{-} (B,X).
$$

Participation permits A from X, B from B and C from $(B,X)$. The participants
are distinct by their contributions even if their marks coincide. In a Euclidean
representation the answer means $BX=BX/2$, so $BX=0$. This forces B to be the
midpoint of A and C.

If every participant must be a Collection, set $P=(A,B)$ and $Q=(A,(A,C))$ and
supply $Q \mathrel{-} P \mathrel{-} (P,Q)$. Again we may select C, B and A
respectively. This forces the marks of P and Q to coincide. Cancelling the
common contribution of A gives the same midpoint condition.

For four Entities, use two answers.

$$
\begin{aligned}
(A,C)&\mathrel{-}B\mathrel{-}(B,(A,C)),\\
(B,D)&\mathrel{-}C\mathrel{-}(C,(B,D)).
\end{aligned}
$$

The first places B halfway between A and C. The second places C halfway between
B and D. Thus the three successive displacement vectors are identical, and the
Ordering is

$$
AB=BC=CD<AC=BD<AD.
$$

For $n$ Entities do this for each consecutive triple in a list. There are $n-2$
interior Entities. The answers force a single equally spaced line up to
translation, rotation, reflection and uniform scale. Distinct equally spaced
points realize the construction. Even every nested Collection answer follows.

### Why fewer than $n-2$ answers cannot suffice

Start with any realization of any $k<n-2$ supplied answers. Give each individual
Entity $i$ an extra perpendicular coordinate $t_i$. Fix $t_1=0$ to remove
translation. A participant P inherits a coordinate $t_P$ by recursively
averaging. It is a linear function of the individual coordinates.

For each supplied question with judge P and alternatives Q and R, impose just

$$
t_Q=t_R.
$$

Both squared distances in the question increase by the same amount,
$(t_P-t_Q)^2$. The original answer survives, whether strict or tied. The
solution space has dimension at least $n-1-k\geq2$.

Two coordinate functions $t_i,t_j$ must be independent on that space. Otherwise
the coordinate map could not have rank at least two. We can therefore prescribe
$(t_i,t_j)=(L,0)$ in one solution and $(0,L)$ in another. For sufficiently large
finite $L$, Entity 1 favors j in the first drawing and i in the second. All
original points stay distinct and all supplied answers agree. The converse in
Section 37.1 makes both drawings admissible.

Thus even the individual sheet needs at least $n-2$ answers. This proves the
exact best case for all three targets. The extra coordinate is a proof device.
The Observer need not create another Entity.

| Entities | Individual questions | Best with individual questions | Best with Collections |
| -------: | -------------------: | -----------------------------: | --------------------: |
|        3 |                    3 |                              2 |                     1 |
|        4 |                   12 |                              5 |                     2 |
|        5 |                   30 |                              9 |                     3 |
|        6 |                   60 |                             14 |                     4 |
|       10 |                  360 |                             44 |                     8 |
|      100 |              485,100 |                          4,949 |                    98 |
|    1,000 |          498,501,000 |                        499,499 |                   998 |

Dividing the two best-case counts by the number of individual questions gives
$(n+1)/(n(n-1))$ and $2/(n(n-1))$ respectively. The latter measures Collection
answers per individual answer determined.

## What changes if Collections cannot be nested?

Here each participant is either an individual or a pair of distinct individuals.
Even if we require at least one pair in every question, we can simulate an
individual comparison using three simple pairs as shown above. If we require
[all three participants to be pairs](../collections/support/pairs.md), the full
Ordering and the shape each take $n-1$ answers for every $n$ except four. Four
Entities then require four answers, even for individual Similarity.

|  Entities | Minimum with arbitrary nesting | Minimum with simple pairs |
| --------: | -----------------------------: | ------------------------: |
|         3 |                              1 |                         2 |
|         4 |                              2 |                         3 |
|         5 |                              3 |                         4 |
|         6 |                              4 |                         5 |
|         7 |                              5 |                         6 |
|         8 |                              6 |                         7 |
|         9 |                              7 |                         8 |
|        10 |                              8 |                         9 |
| $n\geq11$ |                          $n-2$ |            $n-2$ or $n-1$ |

The [proof through eight](../collections/archive/eight.md) and
[nine- and ten-Entity checks](../collections/archive/ten.md) use a reduction
that applies to every size. These are best-case description lengths. The bounds
apply to each of the three targets. For larger $n$ the two possibilities in the
last cell have not been distinguished here. The regular-simplex lower bound and
direct sorting upper bound below apply unchanged to simple pairs for the two
finite targets.

### One extra answer always suffices

For four Entities supply these three ties.

$$
\begin{aligned}
B &\mathrel{-} A \mathrel{-} (A,C),\\
C &\mathrel{-} B \mathrel{-} (B,D),\\
(B,D) &\mathrel{-} (A,D) \mathrel{-} (A,C).
\end{aligned}
$$

The first gives $2AB=AC$. The triangle inequality then gives $AB\leq BC$.
Similarly the second gives $BC\leq CD$. The last compares $AB/2$ and $CD/2$,
forcing $AB=CD$. All three steps are therefore equal. Both triangle inequalities
must be equalities, so the four points form an equally spaced line.

In general use the first kind of tie on each consecutive triple. The $n-1$
successive step lengths are nondecreasing. One comparison equating the first and
last steps makes all steps equal. Each triple is now straight with its middle
Entity halfway between the others. The last comparison can use the
shared-endpoint construction for three Entities and the disjoint construction
for four or more. This takes $n-1$ answers in all.

### Checking that the extra answer is necessary through five Entities

The check below rules out every set of $n-2$ simple questions, whatever answers
are supplied. It uses a stronger version of the extra-coordinate argument. For
each question with judge P, we may impose **either** of the following equations
to preserve its answer.

$$
t_Q-t_R=0 \qquad\text{or}\qquad 2t_P-t_Q-t_R=0.
$$

Either equation makes the added squared distances equal. Represent each
participant by twice its contribution vector. For example, $(A,B)$ has one unit
on each of A and B, while A alone has two units on A. The equations thus have
integer coefficients. Scaling an equation or exchanging the two equations
changes nothing. Repeating a pair of equations leaves at most $n-3$ independent
constraints when choosing one per question, which we already know cannot
suffice.

For every set of distinct equation pairs, try all ways of choosing one equation
per question. Fix the last coordinate at zero. Three tests suffice to rule out
every case for $n=3,4,5$.

1. **More than one free coordinate.** If the rows are dependent, the earlier
   dimension argument supplies two different individual answers.
2. **Opposite preferences.** Otherwise each choice gives one line of solutions.
   If two lines strictly favor opposite alternatives in any individual
   comparison, append a sufficiently large multiple of each direction
   separately. These two extensions preserve all supplied answers and disagree
   on that comparison.
3. **One common direction with a repeated coordinate.** Suppose every choice
   gives the same line, generated by $t$, and $t_i=t_j\ne t_k$ for distinct i,
   j, k. Both equations hold for every supplied question, so $t_P=t_Q=t_R$ in
   each. In any realization replace each point $x_a$ by $x_a+t_a v$ for an
   arbitrary vector $v$. Every supplied triple translates together. Relative to
   i and j, point k can move arbitrarily close to either one. Avoid the finitely
   many vectors that would make distinct points coincide. Thus k's comparison of
   i and j is undetermined.

The last operation changes the existing coordinates. Merely adding a
perpendicular coordinate would preserve k's comparison in the third case.

The [verification code](#simple-pair-verification-code) uses the Python standard
library. Distinct participants with at least three individuals in their union
satisfy Participation here. Each participant has size one or two and every two
distinct participants cover at least two individuals. The enumeration orders
questions by their smallest representative under relabeling, then uses the
remaining symmetries to reduce the second question. The last column counts cases
checked after these reductions, including some symmetry duplicates.

| Entities | Distinct equation pairs | Cases checked |
| -------: | ----------------------: | ------------: |
|        3 |                      24 |             5 |
|        4 |                     195 |           899 |
|        5 |                     870 |     1,227,654 |

## Describing an Ordering

If each question directly compares two individual differences, **every Ordering
has minimum description length $m-1$**. List the differences in order, keeping
ties together. Give the $m-1$ comparisons between neighbors. Transitivity
recovers the rest.

For necessity, draw a graph on the $m$ differences with one edge per supplied
comparison. With fewer than $m-1$ edges there are disconnected components. We
can preserve the order within each component and put the components in either
order. Each resulting ranking is realizable.

The reason is useful throughout these notes. The squared distances of a regular
simplex have an open neighborhood of realizable squared distances. Taking Entity
1 as origin, the Gram matrix of the other points has entries

$$
G_{ij}=\tfrac12(d_{1i}^2+d_{1j}^2-d_{ij}^2).
$$

At the regular simplex this matrix is positive definite and remains so for small
perturbations. Assigning squared distances $1+\epsilon r$ in order of rank $r$,
with a common rank for ties, realizes any weak Ordering for sufficiently small
positive $\epsilon$.

### Why some universes still require $m-1$ arbitrary Collection answers

Consider that same regular simplex. Every individual answer is a tie. Since any
two disjoint differences can be linked through a difference sharing an endpoint
with each, these ties force all $m$ distances equal.

Write $p_i,q_i$ for the contributions to participants P and Q. An individual
Entity contributes all its weight to itself. Expanding the squared distance
between marks and using $\sum_i(p_i-q_i)=0$ gives

$$
d(P,Q)^2=-\sum_{i<j}(p_i-q_i)(p_j-q_j)d_{ij}^2.
$$

So every supplied tie gives at most one homogeneous linear constraint on the $m$
squared distances. Every supplied strict answer persists throughout a
sufficiently small neighborhood. With fewer than $m-1$ answers the tie equations
leave dimension at least two, including the common scale direction. A small
perturbation in an independent direction keeps all supplied answers and changes
the Ordering, hence some individual answer. This proves the worst description
bound for both finite targets. The upper bound follows from the neighbor
comparisons above.

### What if we want every Collection answer?

The equally spaced line is a special case. For a generic universe no finite set
of answers determines the entire shape. For example, choose positive squared
distances near the regular simplex that are linearly independent over the
rationals. The coefficients in the displayed formula are dyadic rationals. Any
tie must then hold identically. Finitely many strict answers permit a small
change of shape. By uniqueness in Section 37.1 some Collection answer changes.
Thus there is no finite worst-case guarantee for this target.

## Discovering the answers when we cannot choose them

Let $Q_O(n)$ denote the optimal worst-case number of adaptive questions for the
full Ordering. For both direct comparisons and arbitrary Collections,

$$
\lceil\log_2(m!)\rceil \leq Q_O(n)
\leq m\lceil\log_2m\rceil-2^{\lceil\log_2m\rceil}+1.
$$

For the lower bound, take one generic realization of each strict Ordering as
above. On those inputs every question either always ties or has at most two
outcomes. A decision tree must distinguish $m!$ inputs. For the upper bound,
merge sort the differences, splitting as evenly as possible. Each merge costs at
most the combined size minus one. Summing over the tree yields the stated bound.
Ties can be handled by merging equal groups together.

The same generic realizations give a binary lower bound for individual
Similarity. Each strict sheet represents at most $\lfloor n/2\rfloor^m$ strict
Orderings. At each step in listing differences from smallest to largest, the
possible next differences must be pairwise disjoint. Otherwise the sheet already
compares two of them. Hence at least

$$
\log_2(m!)-m\log_2\lfloor n/2\rfloor
$$

questions are necessary in the worst case. Learning the full Ordering suffices
for the upper bound. Both finite targets therefore cost $\Theta(n^2\log n)$
adaptively, even with arbitrary Collections. Relative to the $\binom m2$ direct
Ordering comparisons the required proportion is $\Theta(\log n/n^2)$.

The [weighted insertion argument](../collections/support/adaptive_general.md)
sharpens these estimates. The leading terms are $\tfrac12 n^2\log_2 n$ for
individual Similarity and $n^2\log_2 n$ for the full Ordering, with errors of
order $n^2$. Thus discovering the full Ordering costs asymptotically twice as
many questions. A version also covers
[arbitrary starting Collection answers](../collections/support/adaptive_prior.md).

### Four Entities

For six differences the information lower bound for the Ordering is ten. The
exact direct search below attains ten. For the individual target there are 426
strict sheets, giving a counting lower bound of nine. A
[stronger lower bound](../collections/support/adaptive.md) shows that **even
with arbitrarily nested Collections, ten questions are necessary and sufficient
for either target**. This holds when the Observer has to succeed whatever
answers it receives.

The two pairs of columns below count additional answers. Each pair uses
different permitted questions. The right pair concerns direct comparisons,
including those implemented by simple Collections. It excludes the nested
midpoint construction.

| Starting facts                | Individual only, best | Individual only, guarantee | Full Ordering, best | Full Ordering, guarantee |
| ----------------------------- | --------------------: | -------------------------: | ------------------: | -----------------------: |
| None                          |                     5 |                         10 |                   5 |                       10 |
| $AB=BC$                       |                     4 |                          7 |                   4 |                        7 |
| $AB<BC$                       |                     4 |                          9 |                   4 |                        9 |
| $AB=BC$, $AD=CD$              |                     3 |                          5 |                   3 |                        5 |
| $AB=BC=CD=AD$ from three ties |                     2 |                          2 |                   2 |                        3 |

In the last row, compare each diagonal to the common side length. This settles
every individual question. If both diagonals are shorter than the sides, for
instance, their mutual order remains unknown. Three classes can have six strict
orders, requiring three questions in the worst case.

### Five Entities

The [five-Entity search](../collections/support/adaptive_five.md) gives a first
separation between the costs of the two targets and the two question sets.

| Target                          | Individual questions alone | Simple Collections allowed | Arbitrary nesting allowed |
| ------------------------------- | -------------------------: | -------------------------: | ------------------------: |
| All 30 individual answers       |                         21 |                         20 |                        20 |
| Full Ordering of 10 differences |                 Impossible |                         22 |                        22 |

One comparison of disjoint differences per run suffices for the saving in the
first row. In the second row, individual questions cannot distinguish Orderings
differing only by swapping two consecutive disjoint differences. The binary
lower bound for $10!$ strict Orderings is 22.

To attain 22, compare five pairs of differences and sort their larger members in
seven comparisons. To sort five items within that budget, compare two pairs and
their larger members. This gives a chain of three. Insert the fifth item into
it, then insert the remaining smaller member before its partner. Each insertion
considers at most four positions, costing at most two.

Relabel the original pairs $a_i\le b_i$ in increasing order of $b_i$. The chain
starts $a_1,b_1,b_2,b_3,b_4,b_5$. Insert $a_3$ and then $a_2$, each before its
partner, in at most two comparisons each. Insert $a_5$ and then $a_4$, each
before its partner, in at most three comparisons each. This uses $5+7+4+6=22$.
Use the tie handling described below.

## Reproducing the four-Entity checks

The [Part II notes](notes.md) cover the individual-only columns. Run the
following Python from this directory for the other counts. The first half uses
weak Orderings. The adaptive search uses strict permutations after contracting
initial ties. Break new ties consistently by label and record them. At a
terminal node every required comparison has a directed path of asked
comparisons, since otherwise strict extensions in either order would be
possible. A path represents a tie exactly when all its steps were ties. Thus the
strict guarantee also handles ties for direct questions.

```python
from functools import cache
from itertools import combinations, permutations, product

from questions import questions

local = questions(4)
# Indices in lexicographic order are AB, AC, AD, BC, BD, CD.
orders = [x for x in product(range(6), repeat=6)
          if max(x) + 1 == len(set(x))]
for sign in (None, -1, 0, 1):
    rows = [x for x in orders if sign is None or
            (x[1] > x[4]) - (x[1] < x[4]) == sign]
    sheets = {tuple((x[i] > x[j]) - (x[i] < x[j]) for i, j in local)
              for x in rows}
    assert all(len(set(col)) == 3 for col in zip(*sheets))
    print(sign, len(sheets), len(rows))


def search(size, target=None, one_strict=False):
    rows = list(permutations(range(size)))
    masks = {(i, j): sum(1 << k for k, x in enumerate(rows) if x[i] < x[j])
             for i, j in combinations(range(size), 2)}
    required = [masks[q] for q in target] if target else list(masks.values())

    @cache
    def depth(state):
        if all(state & mask in (0, state) for mask in required):
            return 0
        return 1 + min(max(depth(left), depth(state ^ left))
                       for mask in masks.values()
                       if (left := state & mask) not in (0, state))

    return depth(masks[0, 1] if one_strict else (1 << len(rows)) - 1)


assert [search(k) for k in (6, 5, 4, 3)] == [10, 7, 5, 3]
assert search(6, one_strict=True) == 9
assert search(6, target=local) == 10
```

This search branches only on direct comparisons. A state containing only
Orderings cannot generally predict a nested Collection answer. Two shapes can
have the same Ordering and different relative lengths.

## Simple-pair verification code

```python
from functools import cache
from itertools import combinations, combinations_with_replacement, permutations, product
from math import gcd


def normal(v):
    d = gcd(*v)
    if not d:
        return v
    if next(x for x in v if x) < 0:
        d = -d
    return tuple(x // d for x in v)


def factors(n):
    participants = list(combinations_with_replacement(range(n), 2))
    for p in participants:
        for q, r in combinations(participants, 2):
            if p in (q, r) or len(set(p + q + r)) < 3:
                continue
            u = tuple(q.count(i) - r.count(i) for i in range(n))
            v = tuple(2*p.count(i) - q.count(i) - r.count(i) for i in range(n))
            yield tuple(sorted((normal(u), normal(v))))


def rename(pair, perm):
    return tuple(sorted(normal(tuple(row[i] for i in perm)) for row in pair))


def cases(n, pairs):
    # Normalize the first question, then the second under the remaining symmetries.
    group = list(permutations(range(n)))
    key = {p: min(rename(p, g) for g in group) for p in pairs}
    for p in set(key.values()):
        if n == 3:
            yield (p,)
            continue
        stabilizer = [g for g in group if rename(p, g) == p]
        for q in pairs:
            if key[q] < p or q == p or any(rename(q, g) < q for g in stabilizer):
                continue
            if n == 4:
                yield p, q
                continue
            for r in pairs:
                if key[r] >= key[q] and r not in (p, q):
                    yield p, q, r


def det(rows):
    if len(rows) == 1:
        return rows[0][0]
    return sum((-1)**j * x * det([r[:j] + r[j+1:] for r in rows[1:]])
               for j, x in enumerate(rows[0]))


@cache
def preferences(t):
    left = right = 0
    for i in range(len(t)):
        for j, k in combinations(range(len(t)), 2):
            if i in (j, k):
                continue
            a, b = abs(t[i] - t[j]), abs(t[i] - t[k])
            left = 2*left + (a < b)
            right = 2*right + (b < a)
    return left, right


@cache
def direction(rows):
    # Fix the last coordinate at zero, then use signed maximal minors.
    a = [row[:-1] for row in rows]
    v = tuple((-1)**j * det([r[:j] + r[j+1:] for r in a])
              for j in range(len(a)+1)) + (0,)
    t = normal(v)
    return t, *preferences(t)


def ruled_out(case):
    left = right = 0
    lines = set()
    for rows in product(*case):
        t, a, b = direction(tuple(sorted(rows)))
        if not any(t):
            return True
        left |= a
        right |= b
        if left & right:
            return True
        lines.add(t)
    return len(lines) == 1 and len(set(t)) < len(t)


for n in (3, 4, 5):
    pairs = set(factors(n))
    count = 0
    for case in cases(n, pairs):
        if not ruled_out(case):
            raise ValueError(case)
        count += 1
    print(n, len(pairs), count)
    direction.cache_clear()
```
