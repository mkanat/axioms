# Simple Collections through eight Entities

**Three through eight Entities require exactly $n-1$ answers.** This is the
minimum over all universes even when the only target is the individual
Similarity sheet. The
[construction](../support/README.md#how-many-answers-do-simple-collections-save)
forces the exact shape with that many answers. Here is the lower bound.

## Reducing the search to two cases

Suppose that $k=n-2$ simple questions force all the individual answers. We can
test this claim without knowing which answers were supplied. The reduction below
works for every $n$. The finite search at the end rules out such a set of
questions through eight individuals.

### A common order

Each choice of one factor per question gives a line of added coordinates. The
lines can all be oriented and the individuals numbered so that every line has

$$
x_1\leq x_2\leq\cdots\leq x_n.
$$

To see this, combine the lines one at a time. Orient two compatible lines as in
the
[left-to-right order argument](README.md#the-lines-agree-on-left-to-right-order-up-to-reversal-and-ties).
Their sum preserves the order of every pair separated on either line. Each
distance on the sum is the sum of the corresponding distances. Since no strict
answers conflict, the sum preserves every strict answer on either line, and it
ties exactly where both lines tie. So we can repeat this process with the next
line. The
[single-switch lemma](README.md#a-repeated-coordinate-must-split-after-a-single-switch)
ensures that every pair is separated on some line. The final sum therefore
orders all the individuals strictly.

Translate and scale each line so $x_1=0$ and $x_n=1$. For $i<j<h$, the sign of

$$
x_i+x_h-2x_j
$$

records which endpoint is farther from j. On the different lines this expression
cannot take both positive and negative values.

### What happens if we bring the endpoints together?

Write $a_i=p_i-q_i$ and $b_i=p_i-r_i$ for the two arms of question i, again
using twice the participant contributions. Its squared-distance test, up to a
factor of four, is

$$
H_i(x)=(a_i x)^2-(b_i x)^2.
$$

Here the coefficients are rows acting on the column $x$. We also write $H_i$ for
the symmetric matrix of this form. The two factors are $a_i-b_i$ and $a_i+b_i$,
up to sign.

On the $k$-dimensional subspace $W$ where $x_1=x_n=0$, the span of the $H_i$
**must contain a positive definite matrix**. Otherwise the separation argument
for the
[exact-shape criterion](README.md#a-criterion-for-the-stronger-target-in-any-size)
gives a nonzero positive semidefinite matrix $G$ on $W$ with
$\langle H_i,G\rangle=0$ for all i. Factor $G=ZZ^T$. Appending the columns of
$Z$ preserves all supplied answers. In these columns the endpoints coincide, and
some interior individual j is elsewhere. By scaling $Z$ we can make 1 favor n
over j. Yet j is strictly to the left of n on at least one of the ordered lines,
which makes 1 favor j over n. This contradicts the supposed inference.

Exchange the alternatives of each question as needed so the positive definite
combination has nonnegative weights $w_i$. Every weight is positive and the
$a_i$ are independent on $W$. Otherwise some nonzero $x\in W$ annihilates all
the positive-weight $a_i$, making the combination nonpositive.

### Interpolating between the two factors

Keep $x_1=0$, and let $s_i$ vary independently in $[-1,1]$. Consider

$$
(a_i-s_i b_i)x=0 \quad (1\leq i\leq k),\qquad x_n=1.
$$

These equations always have a unique solution $x(s)$. A nonzero vector in the
homogeneous kernel would lie in $W$ and satisfy $H_i(x)\leq0$ for every i,
contradicting positive definiteness. The square coefficient determinant is
therefore nonzero and has constant sign throughout the cube.

The vertices give the original lines. Every other solution is a convex
combination of them. Indeed, the determinant and each Cramer numerator are
affine in each $s_i$ separately. Interpolating each in turn expresses them as
weighted sums of their vertex values with the same weights. Dividing by the
determinant gives weights for the solutions proportional to

$$
|\det D(\varepsilon)|\prod_i \frac{1+\varepsilon_i s_i}{2},
\qquad \varepsilon_i\in\{-1,1\},
$$

where $D$ is the square coefficient matrix. Thus every solution is ordered and
respects the weak midpoint comparisons above.

At the center $z=x(0)$ every vertex has positive weight. Hence $z$ has
**distinct entries**. If $z_i+z_h=2z_j$ for any $i<j<h$, the same equality holds
at every vertex and therefore throughout the cube.

### Which equations can vary?

Use the coordinates

$$
t=x_n,\qquad y_i=a_i x.
$$

They form a coordinate system on $x_1=0$ by independence on $W$. In these
coordinates the interpolated equations read $y_i=s_i b_i x$, with $t=1$.

Initially let every $s_i$ be zero. Then let one parameter at a time become free
to vary over its interval. We maintain a set $I$ of free indices for which the
solutions span exactly the space with $y_j=0$ outside $I$. Initially the only
solution is the center, which spans the $t$-axis.

If some $b_i$ outside $I$ is nonzero on this space, it is nonzero at one of the
current solutions. Keep those parameter values and give $s_i$ any nonzero value.
The new solution must have $y_i\ne0$. Otherwise it would still solve the old
system, contradicting uniqueness and $y_i=s_i b_i x$. Thus freeing this index
adds exactly the missing coordinate direction to the span. Continue until no
further index can be freed this way.

There are two possibilities.

1. **Every index becomes free.** The solutions span the whole space with
   $x_1=0$. No midpoint equality can hold at the center, since that would give a
   linear relation on every solution. But $a_i z=0$ means that P and Q have the
   same mark there. Since all entries are distinct and no individual is a
   midpoint, P and Q must be two disjoint pairs. In increasing order of their
   four labels the only possibility is the outer pair and the inner pair.
2. **A nonempty set $J$ remains.** Each $b_j$ for $j\in J$ vanishes whenever all
   $y_j$ for $j\in J$ vanish. It therefore depends only on these coordinates.
   Call this a _closed subsystem_. Its arms span a space of dimension $r=|J|$,
   since its $a_j$ are independent. It still has a positive definite combination
   in its own $r$ coordinates. Set $t=0$ and $y_i=0$ for $i\in I$ in the
   original combination. On this subspace each omitted term is
   $-w_i(b_i x)^2\leq0$, so dropping them preserves positive definiteness. At
   the center both arms of every remaining question vanish. The three
   participants therefore have coincident marks and disjoint supports. They use
   five or six individuals, paired from the outside in, with the middle
   individual alone in the five-person case. Their two arms are independent, so
   $r\geq2$.

## The finite check through eight individuals

Run [verify.py](verify.py) with Python 3.12 or later. It uses only the standard
library and integer arithmetic.

```bash
python3 ai/inference/collections/archive/verify.py
```

We work with successive gaps $x_{i+1}-x_i$. Every gap at the center is positive.
In the first case, generate candidate row spaces by adding one outer-pair versus
inner-pair equation at a time. In the second, add both equations saying the
three marks in a five- or six-person support coincide. In each case the verifier
stores a reduced echelon basis with primitive integer rows. If a nonzero row has
only one sign, no positive gaps can solve the equations. We can discard the
whole space and every extension of it.

The generators can be added in increasing index order. If two prefixes span the
same space, retaining the smaller last index permits every continuation of
either prefix. Generators already in the span cannot enlarge it. Once a
candidate space has been found, we reconsider **every** allowed question in that
space, including those passed over while generating it.

### Every index free

At rank $n-2$ the gaps are determined up to scale. Discard every center having a
midpoint. Through seven individuals none remain. Eight individuals leave just
these two lists, reflections of each other.

$$
(0,2,5,6,11,13,14,18),\qquad (0,4,5,7,12,13,16,18).
$$

For each list there are seven disjoint-pair equations and three independent
choices of six. For each choice try both designations of the judge for each
equation and every remaining simple participant as the other alternative. When
testing the first $d$ questions, use all $2^d$ settings of their parameters at
$\pm1$, with the others at zero. Signed maximal minors give the gaps up to
scale. Their sum is the coefficient determinant above up to a fixed sign.
Require that sum to retain its nonzero sign from the center, that normalized
gaps be nonnegative, and that no midpoint comparison reverse. Every possibility
fails by the second question.

### A closed subsystem

For each candidate span of dimension $r$ use its pivot columns as coordinates.
This is an isomorphism on the row space. For every triple of coincident marks in
the span try all three judges. Use the two factors

$$
u=q-r,\qquad v=2p-q-r,
$$

where the letter $r$ in this display stands for the alternative's row.

For a successful subsystem, every choice of one factor per question gives a
basis, and the determinant signs must agree after possibly changing the signs of
individual factors. Indeed, the positive definite combination on the subsystem
gives the same interpolation argument in its own coordinates. The two factors
for each question are $a_i\pm b_i$ up to signs, so the determinants at the
vertices all have the same sign in that convention.

The verifier groups the questions by their first factor and tries every basis
$U$ of $r$ first factors. Let $V$ collect the corresponding second factors.
Replacing rows in $U$ by the same rows of $V$, then multiplying on the right by
$U^{-1}$, replaces those rows of the identity by rows of $VU^{-1}$. The ratio of
determinants is therefore exactly the corresponding principal minor of
$VU^{-1}$. The required sign agreement says that every principal minor is
nonzero and has the sign of its diagonal product. The one-row replacements
determine all the individual sign changes.

The code uses cofactors for the columns of $U^{-1}$. Arbitrary nonzero row or
column scalings preserve this sign test. As each row of $V$ is chosen, all newly
determined principal minors are tested immediately.

| Individuals | Candidate spans of ranks 2 through $n-2$ | Surviving subsystems |
| ----------: | :--------------------------------------- | -------------------: |
|           7 | 28, 1, 146, 33                           |                    0 |
|           8 | 84, 9, 1,648, 1,423, 656                 |                    0 |

These are counts of candidate spaces under the stated pruning, including some
spaces that might have no positive gaps. There are no survivors in either case.
Thus seven individuals need six simple answers and eight need seven, already for
the individual Similarity target.
