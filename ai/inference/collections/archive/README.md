# Research archive for simple Collections

The [supporting studies](../support/README.md) cover counts, bounds and question
strategies.

The [practical guide](../deduction.md) covers inference from known answers. This
archive records attempts to prove that simple Collections always require one
more answer than nested Collections. The general case remains open.

- The arguments below include the
  [six-Entity check](#reproducing-the-six-entity-proof).
- [Eight Entities](eight.md) reduces the problem to two cases.
- [Nine and ten Entities](ten.md) extends the finite checks.
- [The integer obstruction](lattice.md) rules out some closed subsystems.

## How to disqualify a set of questions

Represent a participant P by twice its individual contributions, a vector $p$.
An individual contributes a 2 at its own index. A simple pair contributes a 1 at
each of two indices. A realization is a matrix $X$ with one row per individual
position, so P's mark is $p^T X/2$.

For a judge P comparing Q and R put

$$
u=q-r,\qquad v=2p-q-r.
$$

The difference between the two squared distances is $-(u^T X)\cdot(v^T X)/4$.
Both coefficient vectors sum to zero. Exchanging the factors or rescaling either
by a nonzero scalar preserves the question up to possibly reversing the two
strict answers. We need only one copy of each unordered pair of factors, even
when testing all possible answers.

**The method preserves any supplied answers.** Start from any realization of
those answers. We need only produce two realizations with different individual
answers. The auxiliary configurations used below may have coincident points.
Appending them as perpendicular coordinates to the original realization
preserves distinctness.

### Adding one coordinate

For each question choose either $u^Tt=0$ or $v^Tt=0$. Append the coordinate
column $Lt$ to $X$. The new term in each dot product vanishes. Any strict
individual preference on the line $t$ dominates the old preference when $L$ is
sufficiently large. Fix the final coordinate of $t$ at zero to remove
translation.

The
[earlier tests](../../notes/collections.md#checking-that-the-extra-answer-is-necessary-through-five-entities)
give three ways to rule out a set of $n-2$ questions.

1. A choice of rows is dependent. The solution space has dimension at least two.
   Two independent coordinate functions let us make the last Entity favor either
   of two others.
2. Two choices give opposite strict preferences on some individual question.
3. Every choice gives the same line and two entries of its generator coincide.
   Both factors of every question then annihilate $t$. Replacing $X$ by
   $X+t w^T$ translates every supplied triple together. If $t_i=t_j\ne t_k$,
   this moves k relative to i and j, allowing k to favor either one. Avoid the
   finitely many choices of $w$ causing a collision.

For six Entities and four questions, 631 cases in the enumeration below survive
these tests. The following two arguments rule out all 631.

### A shear when one question still constrains the motion

Suppose two allowable added directions $t,s$ satisfy $t_i=t_j$ and $s_i=s_j$ for
some $i\ne j$. Suppose both factors annihilate $t$ for every question except
one. For the exception, exchange factors if necessary so that

$$
u^Tt\ne0,\qquad v^Tt=0,\qquad v^Ts\ne0.
$$

First append $s$ to the original realization, giving $Y=[X\ s]$. Set $b=v^TY$.
Its last coordinate is nonzero. By contrast the nonzero vector $Y_i-Y_j$ has
last coordinate zero. Thus there is a vector $w$ perpendicular to $b$ with
$w\cdot(Y_i-Y_j)\ne0$. For example, project $Y_i-Y_j$ onto the orthogonal
complement of $b$.

Now replace $Y$ by $Y+\lambda t w^T$. All but one of the supplied triples
translate together. In the exceptional dot product the second vector stays $b$
and the first changes only by a multiple of $w$. The answer is preserved.

Choose k with $t_k\ne t_i$. The difference of squared distances from k to i and
j is affine in $\lambda$, with nonzero slope

$$
2(t_k-t_i)w\cdot(Y_j-Y_i).
$$

The quadratic terms cancel because i and j move together. Large positive and
negative parameters force opposite preferences. Only finitely many parameters
could make two originally distinct points coincide. This handles 558 cases.

### A common direction with all entries distinct

The other 73 cases have one common direction $t$ with distinct entries. Both
factors of every question annihilate it. A shear along $t$ might fail if the
original realization is itself just a copy of that line. We first append
independent coordinates preserving all the supplied answers.

For each question form the symmetric matrix $H_i=u_i v_i^T+v_i u_i^T$. Use the
Frobenius inner product $\langle A,B\rangle=\operatorname{tr}(A^TB)$. Let
$K_{ij}=\langle H_i,H_j\rangle$ and $b_i=\operatorname{tr}(H_i)$. The verifier
checks with integers that

$$
\det K>0,\qquad
\det\begin{pmatrix} K & b \\ b^T & 1 \end{pmatrix}>0.
$$

Since $K$ is a Gram matrix, the first test gives invertibility. The second gives
$b^T K^{-1} b<1$. This is the squared Frobenius norm of the orthogonal
projection $P$ of the identity onto the span of the $H_i$. Consequently $G=I-P$
is positive definite, since $\|P\|_{\mathrm{op}}\leq\|P\|_F<1$. Also
$\langle H_i,G\rangle=0$ for every i.

Factor $G=ZZ^T$. Appending $Z$ to $X$ preserves every supplied dot product
because $2(u_i^TZ)\cdot(v_i^TZ)=\langle H_i,G\rangle$. The resulting points are
affinely independent. In particular no three are collinear. A shear along $t$
can now move k into coincidence with i, or with j, since all entries of $t$
differ. At the first coincidence j is elsewhere, and at the second i is
elsewhere, by noncollinearity. Take sufficiently nearby shears avoiding all
collisions. They give opposite answers.

### A repeated coordinate must split after a single switch

Here is a useful generalization of the shear test, valid for every $n$. Suppose
$n-2$ questions force the individual sheet. Fix any selection of independent
rows, writing $u_a$ for the chosen row and $v_a$ for its alternative at question
a. Write $t$ for its nonconstant direction. If $t_i=t_j$ for two different
individuals, **some change of a single row must separate i and j**.

To see this, call a row active if $v_a^Tt\ne0$. For each active row, change just
that row to obtain a new direction $s^a$. Then

$$
u_a^Ts^a\ne0,\qquad u_b^Ts^a=0\quad(b\ne a).
$$

The first inequality holds because otherwise the new direction would be on the
original line, which fails the new equation. Append every $s^a$ as a separate
coordinate. Each preserves the supplied answers. In the resulting realization Y,
the vectors $u_a^TY$ for active a have an invertible diagonal matrix in the
added coordinates.

If none of these switches separates i and j, the nonzero vector $Y_i-Y_j$ has
zeros in all added coordinates. It cannot belong to the span of those active
vectors. Project it onto their orthogonal complement to obtain w. The shear
$Y+\lambda t w^T$ preserves every supplied answer, since only the second factor
can change and its change is perpendicular to the first. As in the one-question
argument, some k has $t_k\ne t_i$, and k's comparison of i and j reverses as we
vary $\lambda$. This is a contradiction.

## A general proof for a restricted set of questions

**The minimum is exactly $n-1$ for every $n\geq3$** if we allow both of these
kinds of questions and no others.

- Any simple question involving just three distinct individuals, including
  comparisons of their midpoints.
- Any direct comparison of two individual differences, even disjoint ones.

In fact, **even one** question of either kind rules out a successful description
with $n-2$ answers, regardless of which simple questions are used for the
remaining answers.

The upper construction above uses only these questions. For the lower bound,
suppose $n-2$ supplied answers force the individual sheet. By tests 1 and 2,
every selection of factors gives exactly one line of added coordinates, and no
two lines give opposite strict preferences.

### The lines agree on left-to-right order, up to reversal and ties

Let $t,s$ be two nonconstant added coordinates with no opposite strict
preferences. If $t_i<t_j<t_k$, the two endpoints each favor j over the other
endpoint. In s these two preferences must hold weakly. Hence $s_j$ is between
$s_i$ and $s_k$, endpoints included.

Pick i and k minimizing and maximizing t, breaking ties by maximizing
$|s_i-s_k|$ among such pairs. If j ties i in t, j strictly favors i over k.
Therefore $|s_j-s_i|\leq |s_j-s_k|\leq |s_i-s_k|$, where the last inequality
uses the tie-breaking rule. This puts $s_j$ between $s_i$ and $s_k$. The same
holds if j ties k. Thus i and k are extremes of s too. Reverse s if necessary so
that $s_i<s_k$.

Now suppose $t_a<t_b$ but $s_a>s_b$. If $t_i<t_a$, betweenness for i, a, b is
violated. If $t_i=t_a$, then i favors a over b in t and b over a in s. Both are
impossible. So after orientation, every pair separated in both coordinates has
the same order.

### Changing one factor cannot change the line

Consider two selections differing in one question. Say their lines t and s are
different. The unchanged rows are independent, and imposing either final row
leaves dimension one. So t satisfies only the first of the two alternative
equations for the changed question, and s satisfies only the second.

**Direct comparisons.** For $AB$ versus $CD$ the two equations say

$$
t_A-t_B=t_C-t_D,\qquad s_A-s_B=-(s_C-s_D).
$$

We may exchange the names of the lines to get this labeling. Neither difference
can vanish on either line, since then both equations would hold on that line.
But the two pairs have the same relative orientation on t and opposite relative
orientations on s. This contradicts the left-to-right order just proved.

**Three individuals.** Label the three A, B, C. The following are all the
possibilities up to relabeling, swapping factors and scaling each row. The
entries in the middle columns are coordinates in the order A, B, C.

| Two factors          | Line t      | Line s      | Judge | Favors on t | Favors on s |
| -------------------- | ----------- | ----------- | ----- | ----------- | ----------- |
| $(0,1,-1),(1,-1,0)$  | $(1,0,0)$   | $(-1,-1,0)$ | B     | C           | A           |
| $(0,1,-1),(2,-3,1)$  | $(1,0,0)$   | $(-3,-2,0)$ | B     | C           | A           |
| $(0,1,-1),(2,-1,-1)$ | $(1,0,0)$   | $(-1,-2,0)$ | B     | C           | A           |
| $(0,1,-1),(4,-3,-1)$ | $(1,0,0)$   | $(-3,-4,0)$ | B     | C           | A           |
| $(1,-3,2),(1,1,-2)$  | $(-3,-1,0)$ | $(1,-1,0)$  | A     | B           | C           |

To reproduce the first column, take the six vectors given by permutations of
$(2,0,0)$ and $(1,1,0)$. Choose three distinct vectors covering all three
indices, designate one as judge and form the two rows as above. The
[small-case enumeration](../../notes/collections.md#simple-pair-verification-code)
does this for $n=3$ and gives 24 normalized pairs before relabeling and five
after. Each restriction to A, B, C must be nonconstant, since a constant would
satisfy both equations. A row $(a,b,c)$ determines the nonconstant triple
$(b,-a,0)$ up to scale and translation. This gives the two middle columns. Every
row of the table exhibits opposite preferences.

Consequently changing the factor of this particular question never changes the
line, whatever the selections for the other questions. Every direction therefore
satisfies both equations for this question. For a direct comparison this
collapses both compared differences to zero. For a three-individual question the
two independent rows make all three entries equal. Either way there is a fixed
pair of individuals tied in every direction. This violates the single-switch
requirement above. This proves the restricted result.

### Why this argument stops

Let $(A,D)$ compare $(B,C)$ and $(B,D)$. Unlike a direct comparison, this
question admits a change between the following two directions, in the order A,
B, C, D.

$$
t=(0,1,2,2),\qquad s=(0,1,3,5).
$$

In t the alternatives coincide and the judge is elsewhere. In s the alternatives
have coordinates 2 and 3 and the judge is at 2.5. Thus each direction satisfies
exactly one equation. They give no opposite strict individual preferences. For
example, in t, B ties the other three, and in s B ranks them A, C, D. The full
lists from nearest to farthest are

| Judge | t                    | s                    |
| ----- | -------------------- | -------------------- |
| A     | B, then C and D tied | B, C, D              |
| B     | A, C and D tied      | A, C, D              |
| C     | D, B, A              | B and D tied, then A |
| D     | C, B, A              | C, B, A              |

This is a local obstruction to the proof. It does not give a set of $n-2$
questions that forces a sheet.

## Reproducing the six-Entity proof

From the repository root, run the following. OpenMP only parallelizes the outer
loop. Omit `-fopenmp` for a serial run.

```bash
g++ -std=c++17 -O3 -fopenmp -fsanitize=signed-integer-overflow -fno-sanitize-recover=all ai/inference/collections/archive/six.cpp -o /tmp/verify-six
OMP_NUM_THREADS=8 /tmp/verify-six
```

Expected output from [six.cpp](six.cpp):

```text
2820 factor pairs, 19 orbits
3876488041 cases, 558 shears, 73 Gram tests, 0 unresolved
```

The verifier constructs all 21 participants, then tries every judge with every
unordered pair of alternatives. It requires distinct participants covering at
least three individuals. This suffices for Participation because any two
distinct participants cover at least two individuals. Repeated factor pairs
cannot help, by the dependent-row test.

The search numbers the factor pairs in blocks under all 720 permutations of the
six names. Every set of four pairs has a lexicographically least sorted
relabeling. Its first member must be least in its orbit. If any permutation
makes the first two or three members lexicographically smaller after sorting, it
also makes the full sorted quadruple smaller. The code skips only prefixes with
such a witness. It leaves some duplicates, so the reported case count is not a
count of inequivalent universes.

For each quadruple there are sixteen choices of rows. Signed maximal minors of
the four-by-five matrix give a direction with the last coordinate fixed at zero.
All minors vanish exactly in the dependent case. The implementation reuses the
first three rows' minors. Two 64-bit masks record which of the 60 individual
questions have received each strict answer across these directions. A shared bit
witnesses opposite preferences. The two additional tests apply only after the
earlier tests fail. No random sampling or floating-point sign tests enter the
proof.

## A criterion for the stronger target in any size

Suppose $n-2$ questions force the **exact shape**. Every row choice must give a
single line. Appending a large multiple of any such direction and rescaling
shows that the original shape must be that line. Indeed the normalized squared
distances converge to those of the line and would have to stay constant
throughout. Thus every choice gives the same direction $t$ up to scale and
translation, with all entries distinct. Both factors of every question
annihilate $t$, so all three participant marks coincide in the forced shape.
Every supplied answer must be a tie.

This reduces the exact-shape question to a matrix test. Restrict the forms $H_i$
to the orthogonal complement of the constant vector and $t$. The answers force
the line **if and only if** their real linear span contains a positive definite
matrix on that complement.

- If such a combination exists, summing the tie equations forces every
  coordinate column to lie in the span of the constant vector and $t$.
- Otherwise separate the subspace of restricted forms from the open convex cone
  of positive definite matrices. A nonzero separating linear functional must
  vanish on the subspace and be nonnegative on the cone. Its representing matrix
  is positive semidefinite by testing limits of rank-one matrices. Factor that
  matrix and lift its columns back into the complement. Appending them to the
  line preserves all the ties and changes the shape.

### When all selections give the same direction

In this case forcing the individual sheet already forces the exact shape. Test 3
excludes any repeated entry of t. In any realization X the shear $X+t w^T$
preserves all supplied answers. If X is not an affine copy of t, some triple i,
j, k has

$$
\frac{X_i-X_k}{t_i-t_k}\ne\frac{X_j-X_k}{t_j-t_k}.
$$

The two negatives of these vectors give different choices of w that move k into
coincidence with i and j respectively. Moving slightly away from each choice
avoids all collisions and yields opposite individual preferences. So a
successful description in this case can only admit affine copies of t.

This gives a further necessary condition. In the forced line, three distinct
simple participants with the same mark have disjoint supports. Two pairs sharing
one individual could coincide only if their other individuals coincided. The
same obstruction applies to an individual and a pair containing it. Thus each
question uses at least five individuals. If both alternatives are pairs in every
question, then

$$
u^T v=(q-r)^T(2p-q-r)=0
$$

by disjointness and equal norms. All the matrices $H_i$ then have zero trace.
Since they annihilate both t and the constant vector, their restrictions also
have zero trace. Their span cannot contain a positive definite matrix.
Consequently at least one question must have an individual as one alternative
and a pair as the other. In particular, questions with three simple pairs as
participants cannot force the exact shape in $n-2$ answers.

### The Ordering target at the minimum

**If $n-2$ simple questions force a full Ordering, they force the exact shape.**
Use the
[interpolation argument](eight.md#interpolating-between-the-two-factors). At the
center $z$, the judge and one alternative have the same mark for every question.
Their two supports must be disjoint because the entries of $z$ are distinct.
They are either a singleton and a pair, or two pairs. In increasing order the
equality says either

$$
2z_j=z_i+z_h\quad(i<j<h)
\qquad\text{or}\qquad
z_i+z_l=z_j+z_h\quad(i<j<h<l).
$$

In the first case we have equality of the two lengths incident to j. In the
second we have equality of the disjoint lengths $ij$ and $hl$. A full Ordering
compares both kinds. On the ordered vertex lines the two lengths in each
comparison can never differ in opposite directions. Their difference is linear
there, and $z$ is a strictly positive average of all the vertices. Equality at
$z$ therefore means equality at every vertex. Hence every vertex satisfies every
center equation. These independent equations have just one normalized solution.
The common-direction argument above now forces the exact shape.

In particular $n-2$ simple answers cannot force any strict Ordering. A
successful description at that price would need all three marks in every
question to coincide. For the individual target alone the disjoint comparisons
might be missing, which is why both cases of the reduction matter.
