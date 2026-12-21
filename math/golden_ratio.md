# How Many Similarity Questions Force the Golden Ratio?

_Written by GPT-6.3 Astra under the direction of Max Kanat-Alexander._

_December 21, 2026_

## Abstract

Four points and three ties are enough to force the golden ratio if we already
know that one point is between two others. How much did we get for free by
assuming that?

Starting with no geometric information, four ties on five points suffice. Both
counts are sharp. With at most three ties, however many points we use, or at
most four points, however many ties we specify, every consistent finite list of
answers admits a drawing in which all squared distances are rational. The square
of the golden ratio is irrational.

## 1. A triangle inside a triangle

Put A and C on a line. I want you to put B somewhere beyond C, so C is between A
and B. How could I tell you _exactly_ where to put B without giving you a
number?

In [Space From Reason Alone](../space/space_from_reason_alone.md) we can ask
which of two things a third is more similar to. It can be equally similar to
both. We'll call that a **tie** and write the thing we're asking in the middle.
For example, $X \mathrel{-} P \mathrel{-} Y$ means P is equally similar to X and
Y. In a drawing, $PX=PY$.

We can also take two things together as a **Collection**, written $(A,C)$. Its
mark in the drawing is halfway between A and C. We can ask questions about that
Collection without creating a point there.

Call that mark M. How far is B from M?

Well, if we have a fourth point D, these three answers will tell us.

1. $A \mathrel{-} D \mathrel{-} (A,C)$, so $AD = DM$.
2. $D \mathrel{-} (A,C) \mathrel{-} B$, so $DM = MB$.
3. $A \mathrel{-} B \mathrel{-} D$, so $AB = BD$.

![A, M, C and B lie in that order on a line. The three blue lengths AD, DM and MB are equal. The whole base AB is as long as BD. The shaded triangle ADM has the same shape as the whole triangle ADB.](figures/golden_triangle.svg)

_Figure 1: The shaded triangle ADM inside triangle ADB._

The little blue triangle is exactly the same shape as the big one. Both have two
equal sides, and they share a base angle at A.

How much did we enlarge the little triangle? Since all three blue lengths are
equal, we can do the whole comparison along the bottom of the picture. Divide
the whole line $AB$ by the blue piece $MB$. Now divide $MB$ by the short piece
$AM$. You get exactly the same number both times!

$$
\frac{AB}{MB} = \frac{MB}{AM} = \varphi
$$

That's the Golden Ratio. So if $AM$ is one unit long, B is exactly $\varphi$
units away from the mark for $(A,C)$, or about 1.618 units.

## 2. How many questions was that?

Three? Well, how did we know that C was between A and B?

Our
[definition of Betweenness](../space/space_from_reason_alone.md#44-betweenness)
says what happens _every time_ A and B agree on a comparison that all three can
make among their Collections. We can't count that as one Similarity question.

What if we don't even know whether any three points are on a straight line? Here
are four ties on five points. They even put C between A and B for us.

Each row says $X \mathrel{-} P \mathrel{-} Y$. Within each column every
occurrence of a letter gets an equal share. For example, $ABBD$ means
$((A,B),(B,D))$, so B has half the say. Repeating a single letter just names
that point. The second row asks whether $((A,B),(B,D))$ is equally similar to
$(C,E)$ and B.

$$
\begin{array}{ccc}
X & P & Y\\
ABBBBCDE & AABCDDDD & AAAACCDD\\
CCEE & ABBD & BBBB\\
CCEE & ADDD & AACC\\
AADDDDDD & ABBBBBBC & AAAAAAEE
\end{array}
$$

![A, the mark M for (A,C), C and B lie in that order on a line. D is above B and E is below B. The right triangle ABD has AD to BD in the same ratio as MB to AM.](figures/golden_four_ties.svg)

_Figure 2: The right triangle ABD and the same division of the line as in
Figure 1._

Try dividing the sloping side of the triangle, $AD$, by the upright side, $BD$.
You get the Golden Ratio again!

Could we do it with fewer questions if we had more points? Or with just four
points if we could ask as many questions as we liked? We'll prove that the
answer to both questions is no.

## 3. What the answers force

A **participant** is a point or a Collection of two distinct participants. Each
member of a Collection contributes half. A description therefore gives each
point a dyadic share, a fraction with a power of two as denominator.
Descriptions with the same shares name the same participant. A question requires
three distinct participants from which we can select three different points, one
from each.

We use the [laws of Similarity](../space/formalized.md#9-laws-of-comparison) and
the two directions of the Euclidean Representation Theorem. Every complete
system of lawful answers has a
[drawing](../space/formalized.md#26-proof-of-the-forward-representation-t1) in
which distinct points have distinct positions, Collections have the marks
described above and greater Similarity means smaller distance. Conversely,
[every such placement](../space/formalized.md#27-proof-of-the-converse-t1) of
the points gives a complete system of lawful answers.

A **record** is a finite list of specified answers. It is consistent if some
complete system gives those answers. It **forces** a ratio if that ratio holds
in every drawing giving those answers. The list is a device for the proof. The
order in which points are created plays no role here, and earlier answers cannot
be changed.

We allow arbitrary finite Collections and impose no dimension bound. Each
distance in a ratio is between two participant marks. We require a positive
denominator. We count a tie as one answer.

**Theorem.** Write $\varphi=(1+\sqrt5)/2$ and let M be the mark of $(A,C)$.

1. Given four distinct points with C between A and B, the three ties in §1 are
   consistent and force $AB/MB=MB/AM=\varphi$.
2. On five distinct points the four ties in §2 are consistent and force
   $MB/AM=AD/BD=\varphi$.
3. If a consistent record has at most three ties **or** uses at most four
   points, it admits a drawing in which every squared distance between
   participant marks is rational. No such record forces a ratio whose square is
   irrational.

The last claim allows any finite number of strict preferences in addition to the
ties. In particular, among finite records with no prior geometric assumptions,
four ties and five points are both necessary and sufficient.

## 4. Proofs of the constructions

### 4.1 Three ties with Betweenness given

The three questions in §1 admit distinct representatives in each role. In the
first question we can select C from M. In the second we can select A from M. The
third uses three individual points.

By the [Betweenness theorem](../space/formalized.md#32-proof-of-betweenness-t5),
A, M, C, B occur in that order on a line. The ties give $AD=DM=MB$ and $AB=BD$.
D cannot be on the line, since it would be halfway between A and M and $AD$
would be smaller than $MB$. Triangles ADM and ABD are isosceles with the same
base angle at A. Matching equal sides and bases gives $AB/AD=AD/AM$. Thus
$x=MB/AM>0$ satisfies $x^2=x+1$, whose only positive solution is $\varphi$. For
existence use $A=(0,0)$, $C=(2,0)$, $B=(1+\varphi,0)$ and
$D=(1/2,\sqrt{\varphi^2-1/4})$.

### 4.2 Four ties alone

Take the four rows in §2. The three lists in each row are distinct. In column
order one can select representatives $(E,D,A)$, $(C,A,B)$, $(E,D,A)$ and
$(D,B,E)$ respectively. Thus the four comparisons satisfy Participation.

Choose a drawing by the representation theorem and denote the point vectors by
lower case letters. Put

$$
u=c-a,\qquad v=2b-a-c,\qquad w=d-e,\qquad z=2d-2b.
$$

Write $x,p,y$ for the marks in one row and $\cdot$ for the inner product.
Expanding $\|x-p\|^2=\|y-p\|^2$ shows that a tie says $(x-y)\cdot(x+y-2p)=0$.
Substituting the shares and clearing the nonzero factors gives $F_i=0$, where

$$
\begin{aligned}
F_1&=(u+2v-w)\cdot(v+w+2z),\\
F_2&=(u-v-2w+z)\cdot(u-w),\\
F_3&=(u+v-2w+z)\cdot(u-v-w-z),\\
F_4&=(2u+v+w-2z)\cdot(u+v+w+z).
\end{aligned}
$$

In fact the four squared distance differences are respectively
$-F_1/64,F_2/8,F_3/8,-F_4/16$. Set $t=\varphi$, $r=v-tu$ and $s=z-tw$. Expanding
with $t^2=t+1$ gives

$$
\begin{aligned}
&-3F_1+(3+3t)F_2-(3+2t)F_3+tF_4\\
&\qquad=\tfrac32\big((2-t)\|r-s\|^2+(3t-4)\|r\|^2+t\|s\|^2\big).
\end{aligned}
$$

Since $3/2<t<2$, all three coefficients are positive. Hence $r=s=0$. In
particular $b-m=t(m-a)$, where $m=(a+c)/2$. This puts B beyond C and gives
$MB=t\,AM$.

To recover the triangle, write $H=\|w\|^2-t\|u\|^2$ and $K=u\cdot w$. After
substitution the first two equations become

$$
-(1+2t)H+(5+7t)K=0,\qquad (2-t)H+(2t-3)K=0.
$$

The coefficients of $H$ have opposite signs and those of $K$ are positive, so
$H=K=0$. Conversely these two equalities together with $v=tu,z=tw$ annul all
four products. In units of $AM$, a witness is

$$
a=(-1,0),\quad c=(1,0),\quad b=(t,0),\quad
d=(t,t\sqrt t),\quad e=(t,(t-2)\sqrt t).
$$

The five points are distinct and the converse of the representation theorem
supplies a complete system. In every solution $AB$ is perpendicular to $BD$,
$AB=(1+t)AM$ and $BD^2=t^3 AM^2$. Thus $AD^2/BD^2=1+t=t^2$, proving the other
ratio.

## 5. Why fewer ties or fewer points cannot suffice

If a record forces the golden ratio, two squared distances must have ratio
$\varphi^2=1+\varphi$ in every drawing. This number is irrational. To rule out
such a record below either bound, it suffices to find one rational Gram matrix
satisfying the record. A Gram matrix lists the inner products of the point
vectors. By the
[finite record test](../space/formalized.md#29-proof-of-the-finite-record-test-t3),
a positive semidefinite matrix satisfying the comparisons and separating the
labels gives a drawing. Since all shares are dyadic, the matrix makes every
squared distance rational, even if the coordinates are irrational.

1. **Keep the ties exact (§5.1).** The ties give linear equations with rational
   coefficients. A small error in a matrix entry can break a tie, so we
   approximate only within the solution space of those equations. The strict
   inequalities survive sufficiently small changes. The remaining difficulty is
   keeping the matrix positive semidefinite.
2. **Use the bound on ties (§5.2).** With at most three independent tie
   equations, either we can approximate directly or we can remove a coordinate
   after a rational change of basis. Each removal makes the matrix smaller,
   however many labels we started with.
3. **Use the bound on labels (§5.3).** With at most four labels, placing one at
   the origin leaves a matrix of size at most three. A symmetric three-by-three
   matrix has only six independent entries. If more than three independent tie
   equations constrain them, at most two free parameters remain.

### 5.1 Proof of the rational reduction

A positive definite matrix stays positive definite under sufficiently small
symmetric perturbations. A singular positive semidefinite matrix can acquire a
negative eigenvalue. When every feasible matrix is singular, we will look for a
nonzero rational vector that every feasible matrix sends to zero. This would let
us remove one coordinate before approximating.

Let $n$ be the number of labels. The empty set needs no proof. Otherwise
translate one label to zero. The unknown Gram matrix $G$ acts on the remaining
$n-1$ formal coordinates. Write $X,P,Y$ for the lists of shares in a question.
For a tie $X \mathrel{-} P \mathrel{-} Y$ form the two lists $f=X-Y$ and
$g=X+Y-2P$, omitting the origin coordinate. Both factors are rational. The
difference of squared distances is $f^{\mathsf T}Gg$. To write this as an inner
product of symmetric matrices, use $\langle G,S\rangle=\operatorname{tr}(GS)$,
where the trace is the sum of the diagonal entries. The tie becomes

$$
 \operatorname{tr}(GS)=0,\qquad S=(fg^{\mathsf T}+gf^{\mathsf T})/2.
$$

Let $L$ be the span of these **tie matrices** $S$. Thus $L^\perp$ consists of
exactly the symmetric matrices satisfying the ties. All the other requirements,
including distinctness of labels, are strict inequalities. We can also keep any
specified denominator positive.

**When a positive definite solution to the ties exists.** If $L^\perp$ contains
a positive definite matrix, mix a sufficiently small positive fraction of it
into a feasible $G$. Finitely many strict inequalities persist. Approximate
within $L^\perp$ using a rational basis. Positive definiteness and the strict
inequalities persist, giving a rational witness.

**Reducing the number of coordinates.** If all feasible matrices kill a common
nonzero rational vector, let the columns of $R$ be a rational basis for its
orthogonal complement and write $G=R G' R^{\mathsf T}$. The new factors are
$R^{\mathsf T}f,R^{\mathsf T}g$. This reduces the size by one, preserves the
form of the problem and lifts rational witnesses to rational witnesses. Size
zero is immediate.

**Finding a common kernel.** Whenever no positive definite matrix lies in
$L^\perp$, there is a nonzero positive semidefinite $Z$ in $L$. Indeed, if $L$
misses the compact convex set of positive semidefinite matrices of trace one,
take a closest member $T$ and set $Y=T-\operatorname{proj}_L T$. Moving from $T$
toward any other member $H$ cannot decrease squared distance to $L$ to first
order. Thus $\langle Y,H\rangle\ge\|Y\|^2>0$. Taking $H=hh^{\mathsf T}$ for each
unit vector $h$ makes $Y$ positive definite in $L^\perp$, a contradiction. Every
feasible $G$ kills the range of $Z$, since $\operatorname{tr}(GZ)=0$ and both
matrices are positive semidefinite. The range need not have an evident rational
basis. To reduce the problem we need only one nonzero rational vector in the
common kernel of the feasible matrices.

### 5.2 Proof that three ties cannot suffice

**Bounding the relevant dimension.** At most three ties give $\dim L\le3$. We
prove the bound under this dimension hypothesis. If the positive definite case
of §5.1 applies, we are done. Otherwise choose a basis from the ties and keep
just the $k$ terms with nonzero coefficients in an expansion of $Z$ from §5.1.
Call these $k$ tie matrices **active**. Let $F$ be the span of their rational
factors. Its dimension $d$ is at most $k$. To see this, write each active term
as a difference of two outer products using

$$
 \frac{fg^{\mathsf T}+gf^{\mathsf T}}{2}
 =\frac{(f+g)(f+g)^{\mathsf T}-(f-g)(f-g)^{\mathsf T}}{4}.
$$

Scale each vector by the square root of the absolute value of the coefficient.
Exchange the two products if the coefficient is negative. Call the vectors in
the added products the positive factors, and those in the subtracted products
the negative factors. Together these vectors still span $F$. Any vector
perpendicular to all the positive factors is perpendicular to the negative ones
by positivity of $Z$. The positive factors therefore span $F$.

**Rank at least $d-1$.** If $Z$ has rank $d$, its range is $F$ and we can
reduce. At rank $d-1$, every feasible form restricted to $F$ is supported on the
same line, $F\cap\ker Z$. If the restrictions all vanish we can again reduce.
Otherwise one restriction is $hh^{\mathsf T}$ for a nonzero $h$ on that line.
Each active tie has a factor perpendicular to $h$. Select one such factor per
tie. Any vector in $F$ perpendicular to the selected factors annihilates the
quadratic form of $Z$, hence belongs to its kernel. The selected rational
equations therefore define this very line. Its perpendicular in $F$ contains a
nonzero rational vector killed by every feasible form.

**Rank one in dimension three.** The preceding cases remove a coordinate
whenever the rank is $d$ or $d-1$. Since $1\le\operatorname{rank}Z\le d\le3$,
only $d=3$ and $Z=xx^{\mathsf T}$ of rank one remain. If $x$ lies on a rational
line, reduce as before. If its coordinates span two dimensions over the
rationals, rescale so $x=a+\lambda b$ with independent rational $a,b$ and
irrational $\lambda$. Membership of $xx^{\mathsf T}$ in $L$ gives rational
polynomials of degree at most two in $\lambda$. If all are identically zero,
$aa^{\mathsf T}\in L$. Otherwise $\lambda$ is quadratic and its real conjugate
gives a second outer product in $L$. Their sum is rational, positive
semidefinite and nonzero. Either way §5.1 gives a rational direction to remove.

Finally, if the coordinates span three dimensions over the rationals, no nonzero
rational vector in $F$ is perpendicular to $x$. Indeed $F$ is rational of
dimension three, and such a vector would put $x$ in a rational plane. Choose a
nonzero rational $y$ in $F$ killed by one active matrix, possible because its
rank is at most two. The space $Ly=\{Sy:S\in L\}$ is then spanned by at most two
rational vectors but contains $Zy$, a nonzero multiple of $x$. This contradicts
the assumed dimension. Repeating the reduction proves rational feasibility.

### 5.3 Proof that four labels cannot suffice

With at most four labels the matrix size is at most three. For $\dim L\le3$
apply §5.2. Otherwise the size is three and $\dim L^\perp=6-\dim L\le2$. By §5.1
we can assume there is no positive definite solution. We now consider the
dimension of the solution space and the rank of a feasible matrix. A
one-dimensional rational solution space allows rational approximation by
positive rescaling. For a rank-one witness $hh^{\mathsf T}$, choose one factor
perpendicular to $h$ per tie as above and approximate $h$ within their rational
common perpendicular. Rank zero is already rational.

**The remaining case.** It remains to handle a rank-two witness in a
two-dimensional solution space with no positive definite member. Up to positive
scaling the witness is $U+\lambda V$ for a rational basis $U,V$, choosing signs
and order as needed. We can vary the parameter slightly while preserving all the
ties and strict inequalities. Two eigenvalues stay positive nearby, so the sign
of the determinant tells us whether the third is nonnegative. If $\det(U+xV)$
vanishes identically, nearby rational parameters work. Otherwise $\lambda$ is a
multiple root, since a simple root would give a positive determinant on one side
and therefore a positive definite member. A nonzero rational polynomial of
degree at most three cannot have a repeated irrational root. The minimal
polynomial of such a root would divide it twice. Thus $\lambda$ is rational.

Below either bound we have a rational Gram matrix. Together with §4.2 this
proves both minima.

## Lean verification

The [Lean proof](lean/ReasonProblem/GoldenRatio.lean) checks that the four ties
in §2 are consistent, that they force the two vector identities in §4.2 and that
both distance ratios follow. It uses the representation results from
ReasonSpace. The proof with Betweenness given and the two lower bounds are
proved here in the text. See the
[verification guide](lean/README.md#how-many-similarity-questions-force-the-golden-ratio)
for the declarations and build instructions.
