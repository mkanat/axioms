# How many answers specify a particular shape?

Here we want every answer about every finite Collection. By
[Section 37.1](../../../../space/space_from_reason_alone.md#371-the-euclidean-representation-theorem)
this means learning the exact shape, allowing an overall change of scale and
rigid motion. We count true answers in a shortest description of a _given_
universe, allowing arbitrary nesting. We assume $n\geq3$.

Write $p=n-1$, let $d$ be the actual affine dimension of the drawing and put
$D=d(d+1)/2$. Alternative drawings can have any dimension. Suppose all squared
distances are rational after one common change of scale. This includes every
drawing with rational coordinates, as well as regular simplices.

**The minimum number of answers is**

$$
\begin{cases}
p-1 & d=1,\\
\max(p,D) & 1<d<p,\\
D-1 & d=p.
\end{cases}
$$

Every count in the display is achieved using only ties. The same lower bounds
apply to irrational squared distances. Some such drawings require infinitely
many answers.

| Entities | On a line | In a plane | In three dimensions | Affinely independent |
| -------: | --------: | ---------: | ------------------: | -------------------: |
|        3 |         1 |          2 |                   — |                    2 |
|        4 |         2 |          3 |                   5 |                    5 |
|        5 |         3 |          4 |                   6 |                    9 |
|       10 |         8 |          9 |                   9 |                   44 |
|      100 |        98 |         99 |                  99 |                4,949 |

Each dimension column gives the **exact** dimension. In particular, once
$n-1\geq d(d+1)/2$ and $d>1$, every such drawing takes $n-1$ answers. This
counts questions. Writing the Collections can take a great deal more space.

## How three ties specify a square

Write $x=B-A$, $y=C-A$ and $z=D-B-C+A$. The shape with $z=0$, $x\cdot y=0$ and
$\|x\|=\|y\|$ is a square with A and D opposite. Give these three ties, each of
which is
[one nested question](lines.md#a-question-can-test-any-rational-dot-product).

$$
\begin{aligned}
(x+y)\cdot (2x-2y-3z)&=0,\\
x\cdot(3y+4z)&=0,\\
(x+2y+z)\cdot(-2x+y+z)&=0.
\end{aligned}
$$

Add them. Everything cancels except $\|z\|^2$, so D is exactly where it must be.
Now the first answer says the sides are equal and the second gives a right
angle. All three answers are true of a square. The same answers exclude every
way to lift a corner out of the plane.

The general construction uses the same idea. Pick questions that describe the
shape in its own dimension, and make their sum detect every displacement outside
that description.

## Why we can count just ties

Take one Entity as origin and put the other $p$ vectors in the rows of $X$. Its
Gram matrix $G=XX^T$ is positive semidefinite, meaning $w^TGw\geq0$ for every
real column $w$. Conversely every such matrix is a Gram matrix. Individual
squared distances are determined by the diagonal and cross entries, and
conversely by the polarization formula. Thus shape is $G$ up to a positive
multiplier.

Every question tests a linear form $u^TGv$ with rational columns $u,v$.
Conversely every such test with both columns nonzero can be asked, by restoring
the coefficient of the origin to make each column sum to zero and using the
[dyadic construction](lines.md#a-question-can-test-any-rational-dot-product).

Suppose some other positive semidefinite $G'$ outside the ray of $G$ satisfies
all supplied ties. Then $G+\epsilon G'$ satisfies them too. It keeps points
distinct and preserves every one of finitely many supplied strict preferences
when $\epsilon>0$ is sufficiently small. It changes the shape. Thus for a finite
description of shape the ties alone must suffice.

This gives a general test, including for irrational data. Take the linear span
of all rational tests $u^TGv=0$ true in the drawing. A finite description exists
exactly when the positive semidefinite matrices satisfying those tests
constitute just the ray of $G$ including zero. In that case take a basis of the
tests. At most $\binom n2-1$ suffice. In particular a generic full rank drawing
with rationally independent squared distances has no finite description. For a
line, each true zero product has a factor vanishing on the line. Those rational
rows must leave just a one-dimensional solution space, so finite specification
of a line is equivalent to rational ratios of its lengths.

## Three lower bounds

1. The
   [extra-coordinate argument](../../notes/collections.md#why-fewer-than-n-2-answers-cannot-suffice)
   gives $p-1$. With $p-1$ answers, choose one factor of each question and set
   it to zero in a new coordinate $t$. A nonzero $t$ exists. The rank-one matrix
   $tt^T$ satisfies all the ties. Exact shape would require it to be
   proportional to $G$. Consequently $d>1$ requires at least $p$ answers.
2. In a basis putting $G$ in the form $\operatorname{diag}(H,0)$ with $H$
   positive definite of size $d$, the leading block has $D$ entries on and above
   its diagonal. Small symmetric changes of that block remain positive definite.
   It takes at least $D-1$ independent equations on this block to leave only
   overall scale.
3. If $d<p$, even $D-1$ equations cannot suffice. Otherwise their restrictions
   to the leading block would have full row rank $D-1$. Add a small positive
   multiple of the identity in the unused block. Solve in the leading block to
   cancel the change in all $D-1$ expressions. The required change is
   proportional to the small multiple, so the leading block stays positive
   definite. This yields a different shape.

## How to reach the bounds

The line case follows by specifying each interior point as a rational fraction
of the displacement between endpoints. For $d\geq2$, rational elimination with
the given Gram matrix supplies an invertible rational change of the $p$
displacement rows. In these coordinates the desired Gram matrix is diagonal,

$$
\operatorname{diag}(h_1,\ldots,h_d,0,\ldots,0),\qquad h_i>0.
$$

One can successively choose a vector of positive squared length and subtract its
rational projections from the other vectors. Once every remaining squared length
is zero the remaining vectors vanish. Write the transformed displacements as
$x_1,\ldots,x_d,y_1,\ldots,y_{p-d}$. All equations below are therefore rational
tests on the original drawing.

### Describe the first $d$ vectors

Ask for all $d(d-1)/2$ pairwise dot products of the $x_i$ to vanish. For each
$i<d$ put $r_i=h_i/h_d$ and require the tie

$$
(x_i+x_d)\cdot(x_i-r_i x_d)=0.
$$

Once the cross terms vanish, this says $\|x_i\|^2=r_i\|x_d\|^2$. These are $D-1$
ties determining the leading block up to scale. If $d=p$, we are done.

### Arrange a cancellation

Assume $d<p$ and set $k=\max(p,D)$. Add one more product to the list. Write
$S=\sum_{i<d}r_i$ and choose a positive integer $M$ sufficiently large. The
product is

$$
\left(\sum_{i<d}x_i+M x_d\right)\cdot
\left(\sum_{i<d}x_i-\frac{S}{M}x_d\right).
$$

It vanishes on the desired drawing. In its expansion the diagonal terms are
exactly those of the sum of the $d-1$ length tests. Subtract those tests. The
remainder has coefficient 2 on each $x_i\cdot x_j$ with $i<j<d$ and coefficient
$M-S/M-1+r_i$ on each $x_i\cdot x_d$. All these coefficients are nonzero for
sufficiently large $M$.

This identity gives a linear combination of the $D$ products which vanishes
identically, with every coefficient nonzero. Absorb each coefficient into the
second factor of its product. Append $k-D$ zero pairs of rows. Denote the two
resulting $k$-by-$d$ arrays of rational coefficients by $A,B$. Thus
$(Ax)\cdot(Bx)=0$ identically, where the dot means the sum over corresponding
rows. The first factors span all $d$ coordinates, since the cross tests have
first factors $x_1,\ldots,x_{d-1}$ and a length test has first factor $x_1+x_d$.
So $A$ has column rank $d$.

### Include all remaining displacements at once

Complete the columns of $A$ to $p$ independent rational columns $[A\ C]$. There
is room since $k\geq p$. Solve for a rational $k$-by-$(p-d)$ matrix $T$ such
that

$$
A^TT=-B^TC,\qquad C^TT=I_{p-d}.
$$

The coefficient matrix $[A\ C]^T$ has full row rank, so these simultaneous
linear equations always have a rational solution. For any added zero rows one
can choose the corresponding unit columns in $C$, ensuring both factors there
are nonzero.

Ask the $k$ ties given by corresponding rows of $Ax+Cy$ and $Bx+Ty$. Every tie
is true on the desired drawing. Summing the products gives identically

$$
(Ax+Cy)\cdot(Bx+Ty)=\sum_j\|y_j\|^2.
$$

The $x$ terms cancel by construction. The mixed terms cancel by the first linear
equation, and the second gives the sum of squares. Therefore all the $y_j$
vanish. The first $D-1$ ties now fix the leading block up to scale. Distinctness
excludes scale zero. This attains all the lower bounds.
