# Starting with three known individual answers

Take four Entities. We already know the answers to three distinct individual
questions and can now choose answers about Collections of arbitrary depth. In
**5,780 of the 5,828 consistent starts**, just one more answer can force all the
individual answers. For the full Ordering, **5,756** can finish in one. The rest
need two.

Here is the entire rule up to relabeling.

| Known comparisons                                           | More for individual Similarity | More for the Ordering |
| ----------------------------------------------------------- | -----------------------------: | --------------------: |
| $AB<AC$, $AB<AD$, $AB<BC$                                   |                              2 |                     2 |
| $AB<AC$, $AB<BD$, $AD<AC$                                   |                              2 |                     2 |
| $AB<AC$, $AD<AC$, $BC<AC$                                   |                              1 |                     2 |
| Everything else, including all consistent starts with a tie |                              1 |                     1 |

The first and third rows compare one difference with three others. In the second
row, AB is the shorter difference in two comparisons and AC is the longer one in
two.

All three exceptional rows are realized by A, B, C, D at $0,1,4,3$ respectively.
Two [nested ties](lines.md) specify that line. No starting triple suffices by
itself because five direct comparisons are necessary.

## Why the three exceptions occur

We use the [last-answer test](two_known.md#a-useful-test-for-the-last-answer).
Write the proposed answer using $F=\|U\|^2-\|V\|^2$. Auxiliary drawings need
only satisfy $F\geq0$ and the weak versions of the three given comparisons.
Opposite strict preferences in two such drawings disprove forcing.

### AB shorter than AC, AD and BC

Only AB is drawn in the [component bound](components.md). The three components
require two more answers.

### AB shorter than AC and BD, with AD shorter than AC

The starting facts are $AB<AC$, $AB<BD$ and $AD<AC$. Write $x=B-A$, $y=D-A$,
$z=C-A$. Then $\|z\|>\max(\|x\|,\|y\|)$ and $\|x-y\|>\|x\|$.

Suppose one further answer suffices. Use the
[last-answer test](two_known.md#a-useful-test-for-the-last-answer) with
$F=\|U\|^2-\|V\|^2\geq0$ on an actual realization. Compare $\|x\|$ with $\|y\|$.
Append one perpendicular coordinate to the shorter of these two vectors, just
enough to make it strictly longer than the other while still below the original
$\|z\|$. If they tied, we can do this to either. If they differed, keep the
original drawing as the witness for the original order. Give the other vector
appended coordinate zero. This preserves $\|x-y\|>\|x\|$, since increasing $x$
adds the same squared increment to both sides and increasing $y$ only helps.

If $V$ involves $z$, choose the new coordinate of $z$ to make the appended entry
of $V$ zero. Otherwise we may choose that coordinate to make $F$ nondecreasing
by making the appended entry of $U$ sufficiently large when $U$ uses $z$. If
neither uses $z$, then the original answer does not restrict $z$ at all. In that
case, make $z$ sufficiently long in either direction along $x$ to reverse the
comparison of AC and BC, preserving all the starting facts.

In the first two cases $\|z\|$ only grows, and the new $F$ is nonnegative. The
last-answer test thus gives the opposite answers to an individual question, so
one further answer cannot suffice.

### AC longer than AB, AD and BC

For individual answers one nested tie suffices. Require $D-B=\frac23(C-A)$. The
[integer check below](#checking-one-vector-equation) verifies this example too.

For the Ordering, put $A=0$, $C=x$, $B=b$, $D=d$ and normalize $\|x\|=1$. The
other conditions are

$$
\|b\|<1,\qquad \|b-x\|<1,\qquad \|d\|<1.
$$

**A proposed last answer always leaves a chord of line drawings to test.** First
suppose $F$ is positive somewhere under the weak conditions. Maximize it on the
compact convex set of Gram matrices of $x,b,d$ with those conditions and
$\|x\|^2=1$. We may take an extreme maximizer. For instance, among maximizers
choose one of largest squared Frobenius norm. Strict convexity of that norm
makes the chosen maximizer extreme.

If its rank is $r$, the symmetric changes on its range have dimension
$r(r+1)/2$. A small change of either sign is possible unless the normalization
and the tight inequalities impose at least that many independent equations. Thus
rank three is impossible and rank two requires at least two of AB, BC and AD to
be tied at one. But those two are incomparable in the starting facts. Mix in a
tiny amount of a near-regular drawing giving either order of them and respecting
the strict starting facts. $F$ stays positive, contradicting forcing. This
leaves rank one.

Take $x=1$. By a small perturbation of the scalar coordinates we get $F>0$ at
some interior point of the rectangle $0<b<1$, $-1<d<1$. There $V=tU$ for some
scalar $|t|<1$. Keeping this affine equation gives a chord of the rectangle on
which $F\geq0$. If the equation is an identity, any chord through the point will
do.

If $F$ can never be positive under the weak conditions, the supplied answer must
be a tie. Then $F$ is nonpositive everywhere. Otherwise append a sufficiently
small perpendicular copy of a drawing with $F>0$ to the original strict
realization and rescale. Since $F$ is a difference of two squares, nonpositivity
makes $U$ proportional to $V$ or both zero. The tie requires at most one vector
equation. Orthogonally project the original drawing onto $x$. The three strict
upper bounds still hold, giving an interior point of the rectangle satisfying
that equation. Again we have a chord with $F\geq0$.

**Every such chord permits opposite answers.** If the two ends meet the opposite
vertical sides, $b$ passes through $1/2$, reversing AB versus BC. If the two
ends meet opposite horizontal sides, $|d|$ goes from one to zero and back. Near
at least one end it exceeds $\max(b,1-b)$ if that end is away from the corners.
A diagonal between corners already crosses $b=1/2$. For adjacent sides away from
the corners, $|d|$ is below $\max(b,1-b)$ at the vertical side and above it at
the horizontal side. If the chord crosses $b=1/2$, use AB versus BC. Otherwise
the same one of AB and BC is larger throughout the interior, so its comparison
with AD reverses. Every chord through a corner meets an opposite side. This
proves the Ordering lower bound.

## Checking one vector equation

There are $\binom{12}3 3^3=5{,}940$ labeled triples of answers. Retain those
realized in one of the 4,683 weak Orderings. There are 5,828. Up to relabeling
we get 253 consistent cases. The [verifier](three_known.py) numbers them from
zero in lexicographic order, using $AB,AC,AD,BC,BD,CD$ and $<$ before $=$ before
$>$ as in the [two-answer check](two_known.md). The exceptions in the first
table are cases 0, 125 and 185. Each occurs 24 times.

For 240 of the 253 cases the verifier exhibits a single vector equation forcing
the full Ordering. Write the equation as $aA+bB+cC+dD=0$. We need only
permutations of the following eight lists of coefficients.

$$
\begin{aligned}
&(-1,-1,1,1),\quad (-2,0,1,1),\quad (-2,-1,1,2),\quad (-3,-1,1,3),\\
&(-3,1,1,1),\quad (-5,-1,1,5),\quad (-5,-1,3,3),\quad (-10,-5,7,8).
\end{aligned}
$$

These include a parallelogram and a midpoint. To check the inference we put A at
the origin, solve the equation for one point, and express all six differences
using the remaining two vectors. If $d\ne0$, we can write $B=d u$, $C=d v$,
$D=-b u-c v$. If $d=0$, exchange C and D.

Scale the two-vector Gram matrix to trace two, giving
$\left(\begin{smallmatrix}1+x&y\\y&1-x\end{smallmatrix}\right)$. Positive
semidefiniteness says $x^2+y^2\leq1$. Each squared length is now affine in
$x,y$. The verifier checks existence with all six lengths positive and then
checks the three possible outcomes of each remaining comparison. Exactly one
must be possible.

To decide feasibility, first replace strict linear inequalities by weak ones.
The point of the resulting polyhedron nearest the origin must be the origin
itself, its projection onto one boundary line or the intersection of two lines.
Check these rational points. At a feasible point inside the disk, we can move
slightly to make the tight inequalities strict exactly when there is a direction
preserving the ties and making a positive dot product with every tight inward
normal. With no ties the normals must lie in an open semicircle. Try each normal
as the first in angular order. With ties, test both directions along the line,
if any. A point on the circle with unresolved strict inequalities can be
ignored. If a different feasible point existed, their midpoint would lie inside
the disk and the nearest point would be interior too.

Run the following from the repository root. The code uses integer arithmetic and
the standard library.

```bash
python3 -m ai.inference.collections.support.three_known
```

The thirteen cases treated separately are the three exceptions above, the seven
cases next and the three cases after them. The verifier checks their names
before counting them.

## Seven further cases with a one-answer construction

| Case | Starting comparisons      |
| ---- | ------------------------- |
| 39   | $AB<AC$, $AB=AD$, $BC=CD$ |
| 130  | $AB<AC$, $AB<BD$, $CD<AC$ |
| 139  | $AB<AC$, $AB=BD$, $AC=CD$ |
| 204  | $AB<AC$, $BC<AC$, $AD<BD$ |
| 205  | $AB<AC$, $BC<AC$, $AD=BD$ |
| 206  | $AB<AC$, $BC<AC$, $AD>BD$ |
| 250  | $AB=AC$, $AB=BD$, $AC=CD$ |

### Two judges with common alternatives

Cases 39, 130, 139 and 204–206 use a common construction. Let P and Q be the
alternatives, U and V the judges. Put

$$
M=(P+Q)/2,\qquad x=(Q-P)/2,\qquad u=U-M,\qquad v=V-M.
$$

| Case | P | Q | U | V |  $s$ |
| ---- | - | - | - | - | ---: |
| 39   | B | D | A | C | $-1$ |
| 130  | D | A | B | C |  $1$ |
| 139  | A | D | B | C | $-1$ |
| 204  | A | B | C | D |  $1$ |
| 205  | A | B | C | D |  $1$ |
| 206  | A | B | C | D | $-1$ |

The starting facts give $x\cdot u\geq0$ and $s x\cdot v\leq0$. Supply one answer

$$
\|v-3s u-s x\|<\tfrac1{10}\|u\|.
$$

Squaring the left side gives $\|v-3s u\|^2+\|x\|^2-2s x\cdot v+6x\cdot u$. Every
term is nonnegative. Normalize $\|u\|=1$. We get PQ below $0.2$, UP and UQ
between $0.9$ and $1.1$, VP and VQ between $2.8$ and $3.2$, and UV within $0.1$
of 2 for $s=1$ or 4 for $s=-1$. The starting facts compare the two lengths
within each close pair. These intervals also satisfy the third starting fact in
each case.

To realize the answers put $M=0$, $x=(0,0.01)$, $u=(1,0.01)$ and
$v=(3s,-0.01s)$. Set the second coordinate of any judge giving a tie to zero.
The left side is at most $0.05$.

### Case 250

The starting facts say $AB=AC=BD=CD$. Set

$$
x=(D-A)/2,\qquad y=(C-B)/2,\qquad z=(A+D-B-C)/2.
$$

Expanding the four equal squared lengths $\|z\pm x\pm y\|^2$ shows $x,y,z$ are
pairwise perpendicular. Supply $\|x\|>2\|y+z\|$. Then
$\|x\|^2>4(\|y\|^2+\|z\|^2)$, so

$$
BC<AB=AC=BD=CD<AD.
$$

For example take perpendicular $x,y$ of lengths 3 and 1 and put $z=0$.

## The last three constructions

Put A at zero, $B=b$, $C=c$, $D=d$. Choose two of the supplied comparisons and
write each as $H_i>0$ by subtracting the shorter squared length from the longer.
In each row of the following table,

$$
-H_1-H_2=\|u\|^2-2c\cdot z.
$$

| Case | Chosen comparisons | Remaining | $u$   | $z$   | Limiting squared lengths |
| ---- | ------------------ | --------- | ----- | ----- | ------------------------ |
| 10   | $AB<AD$, $CD<AC$   | $AB<AC$   | $b$   | $d$   | $(3,27,3,12,5,27)$       |
| 188  | $AB<AC$, $BD<BC$   | $AD<AC$   | $b-d$ | $c-b$ | $(27,27,13,3,3,7)$       |
| 221  | $CD<AC$, $BD<AD$   | $AB<AC$   | $b-d$ | $d$   | $(7,27,3,13,3,27)$       |

Set $\epsilon=1/27{,}000{,}000$. Supply one
[nested answer](lines.md#a-question-can-test-any-rational-dot-product),

$$
c\cdot\left(\tfrac23 u-2z-(\tfrac19-\epsilon)c\right)>0.
$$

Completing the square and setting $AC^2=27$ gives

$$
H_1+H_2+\|u-c/3\|^2<10^{-6}.
$$

All three terms on the left are nonnegative. At zero we have $u=c/3$,
$\|z\|^2=\|u\|^2=3$ and $2c\cdot z=3$. Such vectors exist. Substitution gives
the displayed limiting squared lengths in the order $AB,AC,AD,BC,BD,CD$. Only
the two chosen comparisons are tied, and the remaining starting answer holds.
Mix in a sufficiently small copy of a drawing satisfying all three original
strict comparisons. This gives a valid realization of the supplied answer.

For every compatible drawing $\|u-c/3\|<0.001$. Thus $\|u\|^2$ is within $0.004$
of 3. So $\|z\|^2$ and $2c\cdot z$ are within $0.005$ of 3 since
$\|z\|^2-\|u\|^2$ is one of the chosen differences and $2c\cdot z-\|u\|^2$ is
their sum. Also $2c\cdot u$ is within $0.011$ of 18 and $2u\cdot z$ within
$0.006$ of 1, by Cauchy-Schwarz using $\|z\|<2$. Every displacement is a sum of
$c,u,z$ with coefficients $0,1,-1$. Expanding its squared length gives an error
below $0.1$ from the table. This preserves every strict comparison there. The
two remaining comparisons are given, completing the proof.

## What if we want the entire shape?

Two additional answers suffice for the shape in every case, even when the
prescribed individual answers rule out every line drawing.

### Reusing a tie in a planar drawing

Take a planar drawing of four Entities of affine dimension exactly two, with
rational squared lengths up to a common factor. Suppose we already know one tie
$AB=AC$, with A away from the midpoint of B and C. Set $x=B-C$ and $y=2A-B-C$.
The known tie says $x\cdot y=0$, and both displacements are nonzero. We can
specify this drawing up to similarity in **two further answers**.

Choose a third displacement $z$, independent of $x,y$ as a coefficient row,
which vanishes on the chosen drawing. This can be done rationally by solving for
a kernel vector of the three-by-three Gram matrix with A as origin. Its entries
are rational up to scale by polarization, and $x,y$ have independent images in
the plane. Put

$$
r=\frac{\|x\|^2}{\|y\|^2},\qquad d=-\frac r{4+r},\qquad c=1-d.
$$

These are rational. Supply two
[nested ties](lines.md#a-question-can-test-any-rational-dot-product),

$$
\begin{aligned}
(x+y+z)\cdot(x-r y)&=0,\\
(x+2y+c z)\cdot(x-\tfrac r2 y+d z)&=0.
\end{aligned}
$$

Both are true in the drawing. The coefficients of $x\cdot z$ in the two products
agree since $c+d=1$. Those of $y\cdot z$ agree since $2d-rc/2=-r$. The known
$x\cdot y$ vanishes. Subtracting therefore gives $cd\|z\|^2=0$, so $z=0$. The
first product fixes the length ratio. We have determined the Gram matrix in the
basis $x,y,z$ up to scale, as required. This reasoning allows competing drawings
in any dimension.

### Covering every starting triple

There are $\binom{12}3 3^3=5{,}940$ labeled triples of answers. Group them under
permutations of the four labels.

| Starting facts     | Classes | Labeled triples |
| ------------------ | ------: | --------------: |
| Inconsistent       |       6 |             112 |
| A line is possible |     175 |           4,084 |
| Need a plane       |      78 |           1,744 |

We can choose rational positions in every line case and use the
[two-answer line construction](lines.md). For the remaining 78 classes, five
planar examples suffice up to relabeling. Their squared lengths in
$AB,AC,AD,BC,BD,CD$ order are

$$
\begin{aligned}
&(2,4,5,10,5,5),\\
&(1,1,1,1,1,3),\\
&(1,1,2,4,2,4),\\
&(1,2,5,5,4,5),\\
&(3,4,4,13,13,4).
\end{aligned}
$$

The [verifier](three_known.py) tests consistency against all weak Orderings,
then tries all [line Orderings](four_costs.md) and all relabelings of the five
examples. It checks the planar Gram conditions and requires at least one of the
supplied ties to have its judge away from the midpoint. For $AB=AC$ this amounts
to $BC^2\ne4AB^2$.

Run `python3 -m ai.inference.collections.support.three_known` from the
repository root. Only the Python standard library is needed.
