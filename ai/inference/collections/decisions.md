# What follows in a particular universe?

Suppose we have some answers already. The most direct test for a proposed
inference is to try to draw two universes that agree about everything we know
and disagree about the answer we want. We can turn this into an exact test and
use each disagreement to find a shortest description.

## Two rules about what we can infer

These apply to any finite set of consistent answers, including questions about
nested Collections.

**Only ties are needed to force a tie.** If the supplied ties admit a drawing
that breaks the proposed tie, put a small copy of that drawing perpendicular to
the actual one. Every squared distance between marks increases by the
corresponding squared distance in the small copy. All supplied ties survive. The
supplied strict preferences survive if the copy is small enough. The proposed
tie breaks.

**If both preferences are possible, equality is possible too.** Take drawings
giving the two opposite answers. Place scaled copies in perpendicular spaces,
varying their squared scales from $(1,0)$ to $(0,1)$ with sum one. Every known
answer survives. The difference between the two squared distances varies
linearly and crosses zero. This also shows why, when exactly one answer is
forbidden, it has to be one of the strict preferences.

We assume no dimension cap. Each argument works because of the Euclidean
representation theorem and because a Collection mark combines linearly in the
two copies.

Before testing a proposed answer, we can often
[discard whole groups of questions](independence.md) by linear independence.
There is also a [complete way to prove an inference](deduction.md) using
equations, inequalities and nonnegative squared lengths.

## An example where the three prices differ

Take a square with A and D opposite, and B and C opposite. Thus the four equal
sides are $AB,AC,BD,CD$. Both diagonals are longer. For this particular universe
the minimum description lengths are

| Questions available                   | Individual Similarity | Full Ordering |
| ------------------------------------- | --------------------: | ------------: |
| Individual questions alone            |                     5 |    Impossible |
| All direct comparisons of differences |                     5 |             5 |
| Simple Collections                    |                     4 |             4 |
| Arbitrary nesting                     |                     3 |             3 |

For individual questions, connect the four equal sides with three ties and
compare each diagonal with a side. The diagonals still need not be equal, since
every weak Ordering of the six lengths can occur. Five is the lower bound even
with all direct comparisons. With fewer, the six differences split into
disconnected components, whose relative order we can reverse.

Here are four simple ties that force the exact square. Let $P=(A,D)$ and
$Q=(B,C)$.

1. $P\mathrel{-}A\mathrel{-}Q$.
2. $P\mathrel{-}D\mathrel{-}Q$.
3. $B\mathrel{-}A\mathrel{-}C$.
4. $(B,D)\mathrel{-}(A,B)\mathrel{-}(A,C)$.

The first two place Q at P, since $AQ=DQ=AD/2$. Thus the two diagonals have the
same midpoint and the drawing is a parallelogram. The third makes adjacent sides
equal. The last compares $AD/2$ with $BC/2$, so the diagonals are equal as well.
This forces the square. The exact search below excludes every three-answer
simple description even for the individual target.

With nesting,
[three ties suffice](support/shape.md#how-three-ties-specify-a-square). Two
cannot work. In a line drawing one endpoint would rank all three other Entities
strictly, which no judge does here. Apply the
[line criterion](support/lines.md).

## How to decide whether an answer is possible

For each candidate answer, impose the known answers and that candidate together.
Write $x_{ij}$ for the squared length between individuals $i,j$. If P and Q have
contribution vectors $p,q$, then

$$
d(P,Q)^2=-\sum_{i<j}(p_i-q_i)(p_j-q_j)x_{ij}.
$$

So each answer gives one homogeneous linear equation or strict inequality in the
$x_{ij}$. We also require all $x_{ij}>0$. Index labels starting from zero. Set
$x_{ii}=0$ and use symmetry. The remaining condition is that

$$
G_{ij}=(x_{0i}+x_{0j}-x_{ij})/2,\qquad i,j>0
$$

be positive semidefinite. This is necessary because $G$ is the Gram matrix with
label zero as origin. It is sufficient because factoring $G=XX^T$ recovers the
coordinates. We can fix $x_{01}=1$ by rescaling.

The feasible answers are exactly the consistent outcomes of this test. One
survivor is forced, two or three leave a choice, and zero indicates inconsistent
starting information. Ordinary transitivity can miss an inference here. For
instance, the tie $B\mathrel{-}A\mathrel{-}(A,C)$ gives $2AB=AC$ and the
triangle inequality gives $AB\le BC$. A strict preference by B for C is already
forbidden.

## Finding a shortest description

Specify a particular drawing, a finite menu of questions we may ask, a finite
set of answers we want to force and any previously known answers. Take all true
answers from that drawing.

1. Initially try supplying nothing new.
2. Look for a drawing agreeing with the previous knowledge and the trial answers
   but changing at least one goal. If none exists, the trial works.
3. If we find such a drawing, record every menu question on which it differs
   from the given drawing. Every successful description must include **at least
   one question on that list**. An empty list proves the goal is impossible with
   this menu.
4. Choose a smallest set meeting every list so far and return to step 2.

This proves minimality as well as sufficiency. Every successful description has
to meet all the recorded lists. Every failed trial adds a list that the trial
missed, so that trial can never recur. The menu is finite. This is an exact
algorithm, even though the set of possible alternative drawings is infinite.

For speed we first try to disprove any target ties using only the trial ties. By
the first rule above, we can count just the menu ties that such a drawing
breaks. A sufficiently small perpendicular copy preserves every strict menu
answer at once.

## Running the checker

[decisions.py](decisions.py) uses Python 3.12 or later and the Z3 executable.
Run these commands from the repository root with Z3 on the path. The
repository's pinned solver can also be used by prefixing each Python command
with `uv run --locked --group gcd-search`.

```sh
python3 ai/inference/collections/decisions.py
python3 -m ai.inference.collections.test_decisions
```

Labels are integers starting at zero. A pair of participants denotes their
Collection. The judge goes in the middle. The answer is $-1$ for the left
alternative, 0 for a tie and $+1$ for the right.

```python
from ai.inference.collections.decisions import individual, minimum, possible, simple

A, B, C, D = range(4)
known = (((B, A, (A, C)), 0),)
print(sorted(possible(3, known, (A, B, C))))  # [-1, 0]

square = ((0, 0), (1, 0), (0, 1), (1, 1))
description = minimum(square, simple(4), individual(4))
print(description)
```

Supply integer coordinates to `minimum`. Rational coordinates can be scaled to
integers. An optional fourth argument lists questions whose true answers are
already known. An empty tuple means nothing more is needed, and `None` means the
menu is insufficient. Replace `individual(4)` with `ordering(4)` to ask for the
full Ordering. The tests check both square minima.

The program checks Participation, merges equivalent simple questions and uses
exact arithmetic. There are 195 distinct simple tests on four labels. Through
five labels it imposes the nonnegative principal minors of $2G$. For larger
inputs it uses triangular coordinates, allowing label $i$ its first $i$
coordinates. An orthogonal choice of axes always permits that representation.
The search asks Z3 about polynomial constraints over the reals and a separate
finite choice of questions. It raises an error on an undecided result.

This is a small-case research tool. The search can be expensive. Any finite list
of nested questions can be supplied, but a minimum over that list alone does not
exclude a shorter description using a question outside the list.
