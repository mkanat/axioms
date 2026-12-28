# What if we have to choose all the questions in advance?

On four Entities two well-chosen answers can force the entire Ordering.
Discovering the Ordering by [adapting the questions](adaptive.md) costs ten in
the worst case. **If we have to commit to the questions before receiving any
answers, the minimum is fifteen.** Even arbitrary nesting cannot reduce it.

More generally, starting from nothing, the exact number of questions in one
round is the number of target comparisons.

| Target                | Questions needed in advance | Four Entities |
| --------------------- | --------------------------: | ------------: |
| Individual Similarity |                $3\binom n3$ |            12 |
| Full Ordering         |        $\binom{\binom n2}2$ |            15 |

Here is the proof and a way to count what remains when we already have some
information.

## After direct comparisons

Start with any consistent list of known direct comparisons, including
comparisons of disjoint differences. Merge differences known to be equal. Take
the transitive consequences of the remaining strict comparisons. Now **count
each still incomparable pair of classes that occurs in the target, once**. This
is the exact number of additional questions needed in one round.

For instance, starting with $AB=AC$ on four Entities leaves five classes. All
ten pairs matter for the full Ordering. For individual Similarity the class of
AB and AC can be compared with every other class by an individual question.
Among the other four classes the only disjoint comparison is AD versus BC. Thus
we need nine questions for the individual sheet.

To attain the count, ask one representative of each remaining comparison. For
the lower bound fix one incomparable pair. The two classes can tie with all
other classes at distinct levels. Indeed identifying the pair cannot create a
strict cycle, since there was no strict path in either direction. Give the
merged classes distinct levels in an order respecting the given preferences.

Use the squared distances of the original classes as independent coordinates.
They can be varied freely near the
[regular simplex](lines.md#the-same-answers-can-require-the-maximum), subject to
the given strict comparisons. The proposed tie therefore occupies a relatively
open piece of its own hyperplane in these coordinates.

Every Collection question is linear in the squared distances. Unless one of the
proposed questions has exactly that tie hyperplane, we can take a point in the
piece avoiding every nonconstant question's tie. A sufficiently small change in
either direction breaks the target tie without changing any proposed answer.
Thus each needed hyperplane requires its own question. Different unordered pairs
of classes give different hyperplanes.

## The general rule for arbitrary earlier answers

Let $C$ be the nonempty set of squared-distance vectors compatible with all the
prior answers. For each comparison $f$ let $Z_f$ be the set of points in $C$
where it ties. Ignore targets that never tie or always tie. By
[convexity](adaptive_prior.md#why-one-fixed-way-to-break-ties-works) their
answers are already determined.

A finite list of proposed questions works in one round **if and only if each
remaining target's tie set is an intersection of tie sets of proposed
questions**. More explicitly, the test is

$$
Z_f=\bigcap_{q:\,Z_f\subseteq Z_q} Z_q.
$$

An empty intersection means $C$. We take the intersection over proposed
questions only. This also gives a minimization rule. Seek the shortest list
generating the required tie sets by intersection.

**Sufficiency.** Suppose two compatible universes agree on all proposed answers.
Then they agree on whether each target ties. If they disagreed strictly, the
segment joining them would contain a tie for that target. Every proposed answer
is constant along the segment, so the intersection rule would give a tie at both
ends too.

**Necessity.** Choose a point $x\in Z_f$ tying only those proposed questions
that tie everywhere in $Z_f$. This is possible since $Z_f$ is convex and we have
only finitely many questions. For each unwanted tie, mix in a small amount of a
point in $Z_f$ where that question has a strict answer, preserving all
previously obtained strict answers.

If the intersection is too large, pick $y$ in it outside $Z_f$. Mix a small
positive amount of $y$ into $x$. Every proposed tie at $x$ survives, all the
strict answers survive, and the target tie breaks. This contradicts the
guarantee.

## How earlier Collection answers can change the result

Here is a family where the intersection rule has something to do. Fix $k\ge4$.
We will arrange $\binom k2$ unresolved individual questions so each can only tie
or favor one side. **All $\binom k2$ are needed using individual questions
alone. Exactly $k$ nested questions suffice.**

Take perpendicular vectors $U_1,\ldots,U_k$, each allowed to vanish
independently, and all perpendicular to a nonzero vector $T$. Require
$\|U_i\|<\|T\|/4$. For each pair $i<j$ take a triple of individuals

$$
A_{ij}=O+mT,\qquad
B_{ij}=O+(m+1)T,\qquad
C_{ij}=O+(m+2)T+U_i+U_j.
$$

Use a different $m=10\cdot4^\ell$ for each triple, starting at $\ell=0$.

These are ordinary prior answers. Take $T$ from the first step of the first
triple and recover $O$ from its first point. Write $W_{ij}=C_{ij}-B_{ij}-T$,
using either order for the indices. We can define $U_i$ as
$(W_{ij}+W_{ih}-W_{jh})/2$ with any two other indices. Impose all displayed
relations, orthogonality and bounds by
[rational dot product questions](lines.md#a-question-can-test-any-rational-dot-product),
omitting identities.

Projected onto $T$, there are no midpoint relations except within the designated
triples. In a midpoint equation the offsets of at most two from each block's
start cannot cancel a nonzero multiple of ten. Two powers of four can average to
a power of four only if all three are the same. Thus all other individual
comparisons have squared distances differing by at least $\|T\|^2$ on this line.
The perpendicular correction to any squared distance is less than $\|T\|^2/4$
because at most four different $U_i$ occur. Those answers are fixed.

At $B_{ij}$ the difference between the two squared lengths is
$\|U_i\|^2+\|U_j\|^2$. So the tie set says exactly that both variables vanish.
Each of these pairs can be the only one tied, and there is also a universe with
none tied. Thus each individual question is needed if restricted to individuals.
Asking instead which of the $k$ vectors are zero resolves everything.

For optimality scale $\|T\|=1$. The variables $x_i=\|U_i\|^2$ vary freely in
$[0,1/16)$ and every proposed comparison is affine in them. If its tie set
contains $x_i=x_j=0$, only coefficients of $x_i,x_j$ can remain. It can
therefore help with two different pairs only by testing a single variable common
to both. If we ask $s$ different single-variable tests we still need a separate
test for every pair with at least one untested variable. Consequently the number
of questions is at least

$$
s+\binom k2-\binom s2\ge k.
$$

The last expression is concave in $s$ and the smaller endpoint value is $k$.
